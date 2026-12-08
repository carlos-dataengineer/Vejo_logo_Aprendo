#!/usr/bin/env python3
"""Assiste vários vídeos de uma vez: lista de URLs, arquivo .txt, perfis e playlists.

Cada vídeo passa pelo watch.py normal; os relatórios ficam em arquivos separados
e um índice (lote.md) aponta para todos. Perfis/playlists são expandidos com
`yt-dlp --flat-playlist`, limitados por --limite.

Exemplos:
    python lote.py https://www.tiktok.com/@perfil --limite 5
    python lote.py --arquivo links.txt --detail efficient
    python lote.py URL1 URL2 URL3 --out-dir ./estudo
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(SCRIPT_DIR))

import platforms  # noqa: E402
from download import auth_args, is_url  # noqa: E402
from runtime import configure_stdio, run_text  # noqa: E402

URL_RE = re.compile(r'https?://[^\s<>"\']+')
PASSTHROUGH = ('detail', 'max_frames', 'resolution', 'whisper', 'sub_lang', 'engine', 'question',
               'cookies', 'cookies_from_browser')


def read_sources(items: list[str], arquivo: str | None) -> list[str]:
    sources = list(items)
    if arquivo:
        text = Path(arquivo).expanduser().read_text(encoding='utf-8-sig')
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            found = URL_RE.findall(line)
            sources.extend(found or ([line] if Path(line).expanduser().is_file() else []))
    seen, unique = set(), []
    for source in sources:
        key = platforms.normalize(source) if is_url(source) else str(Path(source).expanduser().resolve())
        if key not in seen:
            seen.add(key)
            unique.append(key)
    return unique


def expand(url: str, limite: int, auth: list[str]) -> list[str]:
    """Troca um perfil/playlist pelas URLs dos seus vídeos (no máximo `limite`)."""
    result = run_text(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', str(limite), *auth, '--', url])
    if result.returncode != 0:
        print(f'[lote] não consegui listar {url}: {result.stderr.strip()[-400:]}', file=sys.stderr)
        return []
    try:
        data = json.loads(result.stdout)
    except ValueError:
        return []
    urls = []
    for entry in data.get('entries') or []:
        link = entry.get('webpage_url') or entry.get('url')
        if link and is_url(link):
            urls.append(platforms.normalize(link))
    return urls[:limite]


def main() -> int:
    ap = argparse.ArgumentParser(prog='lote', description=__doc__.splitlines()[0])
    ap.add_argument('fontes', nargs='*', help='URLs ou caminhos locais')
    ap.add_argument('--arquivo', help='Arquivo .txt com um link por linha (linhas com # são ignoradas)')
    ap.add_argument('--limite', type=int, default=10, help='Máximo de vídeos por perfil/playlist (padrão 10)')
    ap.add_argument('--max-videos', type=int, default=30, help='Teto total do lote (padrão 30)')
    ap.add_argument('--out-dir', help='Pasta do lote (padrão: temporária)')
    ap.add_argument('--detail', choices=['transcript', 'efficient', 'balanced', 'token-burner'])
    ap.add_argument('--max-frames', type=int)
    ap.add_argument('--resolution', type=int)
    ap.add_argument('--whisper', choices=['groq', 'openai', 'whisperx'])
    ap.add_argument('--sub-lang')
    ap.add_argument('--engine', choices=['auto', 'gemini', 'local'])
    ap.add_argument('--question')
    cookies = ap.add_mutually_exclusive_group()
    cookies.add_argument('--cookies')
    cookies.add_argument('--cookies-from-browser')
    args = ap.parse_args()
    if args.limite < 1 or args.max_videos < 1:
        ap.error('--limite e --max-videos precisam ser positivos')

    sources = read_sources(args.fontes, args.arquivo)
    if not sources:
        ap.error('passe ao menos uma URL, um caminho ou --arquivo')
    auth = auth_args(args.cookies, args.cookies_from_browser)

    videos: list[str] = []
    for source in sources:
        if is_url(source) and platforms.is_collection(source):
            found = expand(source, args.limite, auth)
            print(f'[lote] {platforms.detect(source).name}: {len(found)} vídeo(s) em {source}', file=sys.stderr)
            videos.extend(found)
        else:
            videos.append(source)
    videos = list(dict.fromkeys(videos))[:args.max_videos]

    parent = Path(args.out_dir).expanduser().resolve() if args.out_dir else None
    if parent:
        parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='lote-', dir=parent))
    extra = []
    for name in PASSTHROUGH:
        value = getattr(args, name)
        if value is not None:
            extra += ['--' + name.replace('_', '-'), str(value)]

    index = ['# Lote de vídeos', '', f'Pasta: `{work}`', '', '| # | Plataforma | Fonte | Status | Relatório |',
             '|---|---|---|---|---|']
    ok = 0
    for number, video in enumerate(videos, 1):
        name = platforms.detect(video).name if is_url(video) else 'Arquivo local'
        print(f'[lote] ({number}/{len(videos)}) {name}: {video}', file=sys.stderr)
        report = work / f'relatorio_{number:02d}.md'
        cmd = [sys.executable, str(SCRIPT_DIR / 'watch.py'), video, '--out-dir', str(work / f'video_{number:02d}'), *extra]
        result = subprocess.run(cmd, capture_output=True, encoding='utf-8', errors='replace')
        report.write_text(result.stdout or result.stderr, encoding='utf-8')
        status = 'ok' if result.returncode == 0 else f'falhou ({result.returncode})'
        ok += result.returncode == 0
        index.append(f'| {number} | {name} | {video} | {status} | `{report}` |')

    index += ['', f'**{ok} de {len(videos)} vídeos assistidos.** Leia cada relatório e os quadros listados nele.']
    (work / 'lote.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
    print('\n'.join(index))
    return 0 if ok else 1


if __name__ == '__main__':
    configure_stdio()
    raise SystemExit(main())
