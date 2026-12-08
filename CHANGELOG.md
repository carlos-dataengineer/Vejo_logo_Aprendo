# Changelog

## [1.0.0] — 2026-12-08

Primeira versão do **Vejo_logo_Aprendo**, construída sobre o `claude-video/watch` 0.3.2 (MIT, Bradley Bonanno).

### Adicionado
- **`/aprender`**: assiste vídeos, extrai técnicas, consulta a memória, monta um **cronograma em tópicos para aprovação** e só então constrói o projeto (skill, plugin, artefato, agente, automação, app, documento, vídeo, curso).
- **`/evoluir`**: memória de aprendizado local (`~/.vejo-logo-aprendo`) com recuperação TF-IDF, sucesso Bayesiano com decaimento por recência, exploração UCB, fusão de técnicas duplicadas, alertas a partir de ajustes de cronograma e curva de maturidade.
- **Redes sociais** (`platforms.py`): reconhece YouTube, TikTok, Instagram, Facebook, Threads, X, Kwai, LinkedIn, Pinterest, Reddit, Snapchat, Twitch, Vimeo, Dailymotion, Bilibili, Loom e Rumble; remove rastreadores; detecta perfis/playlists; dá dica de login.
- **Lotes** (`lote.py`): vários links, arquivo `.txt`, perfis e playlists em um só comando, com índice `lote.md`.
- **Regra das Gavetas** (`tools/check_gavetas.py`) verificada nos testes e no CI.

### Mudado
- `/watch` virou `/ver`; configuração em `~/.config/vejo-logo-aprendo/.env` (as variáveis `WATCH_*` continuam valendo).
