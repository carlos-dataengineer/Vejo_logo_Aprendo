# Redes sociais suportadas

O download usa o [yt-dlp](https://github.com/yt-dlp/yt-dlp) (mais de 1000 sites). O `platforms.py` reconhece as
redes abaixo para limpar a URL, separar vídeo de perfil/playlist e dar dicas de login.

| Rede | Exemplos | Login? | Perfil/playlist em lote |
|---|---|---|---|
| YouTube (+ Shorts) | `youtube.com/watch?v=`, `youtu.be/`, `/shorts/` | não | canal, `@canal/shorts`, playlist |
| TikTok | `tiktok.com/@u/video/`, `vm.tiktok.com/` | não | `tiktok.com/@u`, hashtag, música |
| Instagram (Reels) | `instagram.com/reel/`, `/p/`, `/tv/` | às vezes | `instagram.com/u` |
| Facebook | `facebook.com/watch?v=`, `fb.watch/` | às vezes | — |
| Threads | `threads.net/@u/post/` | às vezes | — |
| X / Twitter | `x.com/u/status/` | contas protegidas | — |
| Kwai | `kwai.com/@u/video/` | não | — |
| LinkedIn | `linkedin.com/posts/` | às vezes | — |
| Pinterest, Reddit, Snapchat | links de vídeo | não | — |
| Twitch | clipes e VODs | não | `/u/videos`, `/u/clips` |
| Vimeo, Dailymotion, Bilibili, Loom, Rumble | links de vídeo | não | canais/playlists |
| Qualquer outro | a página do vídeo | — | — |

## Login (cookies)

Quando a rede pede login, rode com o navegador em que você já entrou:

```bash
python skills/ver/scripts/watch.py "<url>" --cookies-from-browser chrome
```

O agente só usa cookies quando você pede. Erros 403 geralmente se resolvem atualizando o yt-dlp.
