#!/usr/bin/env python3
"""Reconhece a rede social de uma URL, limpa rastreadores e dá dicas por plataforma.

Só biblioteca padrão. O download de fato continua com o yt-dlp, que entende
mais de mil sites; este módulo só deixa o caminho mais previsível:

- identifica a plataforma (YouTube, TikTok, Instagram, Facebook, X, Kwai…);
- remove parâmetros de rastreio (utm_*, igsh, si, _t…) sem mudar o vídeo;
- diz se a URL é um vídeo único ou uma coleção (perfil, playlist, hashtag);
- sugere autenticação quando a rede costuma exigir login.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass, field
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse


@dataclass(frozen=True)
class Platform:
    id: str
    name: str
    domains: tuple[str, ...]
    # Regex aplicada ao caminho (path) que indica coleção: perfil, playlist, canal…
    collection: str | None = None
    # Parâmetros de query que identificam o vídeo e precisam ser mantidos.
    keep_params: tuple[str, ...] = ()
    login_hint: str | None = None
    notes: tuple[str, ...] = field(default_factory=tuple)


COOKIE_HINT = ('Esta rede costuma exigir login para baixar. Rode de novo com '
               '--cookies-from-browser chrome (ou firefox/edge) usando um navegador em que você já entrou.')

PLATFORMS: tuple[Platform, ...] = (
    Platform('youtube', 'YouTube', ('youtube.com', 'youtu.be', 'youtube-nocookie.com'),
             collection=r'^/(@[^/]+/?(videos|shorts|streams)?|channel/|c/|user/|playlist)',
             keep_params=('v', 'list', 't'),
             notes=('Legendas nativas costumam existir: a transcrição sai rápida e sem custo.',)),
    Platform('tiktok', 'TikTok', ('tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com'),
             collection=r'^/@[^/]+/?$|^/tag/|^/music/',
             notes=('Vídeos curtos e verticais: use --detail balanced para pegar cada corte.',)),
    Platform('instagram', 'Instagram', ('instagram.com', 'instagr.am'),
             collection=r'^/(?!p/|reel/|reels/|tv/|stories/)[^/]+/?$',
             login_hint=COOKIE_HINT,
             notes=('Reels e posts de vídeo funcionam; stories exigem login.',)),
    Platform('facebook', 'Facebook', ('facebook.com', 'fb.watch', 'fb.com'),
             keep_params=('v', 'story_fbid', 'id'), login_hint=COOKIE_HINT),
    Platform('threads', 'Threads', ('threads.net', 'threads.com'), login_hint=COOKIE_HINT),
    Platform('x', 'X / Twitter', ('x.com', 'twitter.com', 'mobile.twitter.com'),
             notes=('Vídeos de contas protegidas exigem login.',)),
    Platform('kwai', 'Kwai', ('kwai.com', 'kw.ai', 'kwai-video.com')),
    Platform('linkedin', 'LinkedIn', ('linkedin.com', 'lnkd.in'), login_hint=COOKIE_HINT),
    Platform('pinterest', 'Pinterest', ('pinterest.com', 'pin.it')),
    Platform('reddit', 'Reddit', ('reddit.com', 'redd.it', 'v.redd.it')),
    Platform('snapchat', 'Snapchat', ('snapchat.com',)),
    Platform('twitch', 'Twitch', ('twitch.tv', 'clips.twitch.tv'),
             collection=r'^/[^/]+/(videos|clips)/?$'),
    Platform('vimeo', 'Vimeo', ('vimeo.com', 'player.vimeo.com'),
             collection=r'^/(channels|showcase|album)/'),
    Platform('dailymotion', 'Dailymotion', ('dailymotion.com', 'dai.ly'),
             collection=r'^/playlist/'),
    Platform('bilibili', 'Bilibili', ('bilibili.com', 'b23.tv')),
    Platform('loom', 'Loom', ('loom.com',)),
    Platform('rumble', 'Rumble', ('rumble.com',)),
)

GENERIC = Platform('generic', 'Outro site (yt-dlp genérico)', (),
                   notes=('O yt-dlp tenta extrair o vídeo de qualquer página; se falhar, baixe o arquivo e passe o caminho local.',))

TRACKING = re.compile(r'^(utm_\w+|igsh|igshid|si|feature|fbclid|gclid|_r|_t|is_from_webapp|sender_device|'
                      r'share_\w+|ref|ref_src|s|mibextid|rdid|xmt|lang|refer|source)$', re.I)


def _host(url: str) -> str:
    host = (urlparse(url).hostname or '').lower()
    return host[4:] if host.startswith('www.') else host


def detect(url: str) -> Platform:
    host = _host(url)
    for platform in PLATFORMS:
        if any(host == d or host.endswith('.' + d) for d in platform.domains):
            return platform
    return GENERIC


def normalize(url: str) -> str:
    """Tira rastreadores mantendo o que identifica o vídeo. Não segue redirecionamentos."""
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        return url
    platform = detect(url)
    query = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
             if k in platform.keep_params or not TRACKING.match(k)]
    return urlunparse(parsed._replace(query=urlencode(query), fragment=''))


def is_collection(url: str) -> bool:
    platform = detect(url)
    parsed = urlparse(url)
    if platform.id == 'youtube' and 'list' in dict(parse_qsl(parsed.query)) and '/watch' not in parsed.path:
        return True
    return bool(platform.collection and re.search(platform.collection, parsed.path or '/'))


def describe(url: str) -> dict:
    platform = detect(url)
    info = asdict(platform)
    info.pop('collection', None)
    info.pop('keep_params', None)
    info['domains'] = list(platform.domains)
    info['notes'] = list(platform.notes)
    info['url'] = normalize(url)
    info['collection'] = is_collection(url)
    return info


def supported_table() -> str:
    rows = ['| Rede | Domínios | Login? |', '|---|---|---|']
    for p in PLATFORMS:
        rows.append(f"| {p.name} | {', '.join(p.domains)} | {'às vezes' if p.login_hint else 'não'} |")
    return '\n'.join(rows)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('uso: platforms.py <url> [<url> ...] | platforms.py --tabela')
    if sys.argv[1] == '--tabela':
        print(supported_table())
    else:
        print(json.dumps([describe(u) for u in sys.argv[1:]], ensure_ascii=False, indent=2))
