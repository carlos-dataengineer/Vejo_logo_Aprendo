# Vejo_logo_Aprendo — guia para agentes

Plugin de Agent Skills (Claude Code, Codex, Cursor, Copilot e +50 hosts) que assiste vídeos de qualquer rede
social, extrai técnicas, propõe um cronograma para aprovação e constrói projetos novos, aprendendo com o próprio
histórico. Python só com biblioteca padrão orquestrando `yt-dlp` e `ffmpeg`.

## Regra das Gavetas (obrigatória)

**Cada partição na sua gaveta.** `python tools/check_gavetas.py` precisa passar antes de qualquer commit; o CI roda o mesmo.

| Gaveta | Guarda | Não guarda |
|---|---|---|
| raiz | README, LICENSE, CHANGELOG, AGENTS/CLAUDE, manifestos ocultos | qualquer outra coisa |
| `skills/<nome>/` | `SKILL.md` + `scripts/` + `references/` (+ `assets/`) de UMA skill | arquivos soltos |
| `docs/` | explicações longas em `.md` | imagens, código |
| `assets/` | imagens e diagramas | texto, código |
| `tools/` | utilitários do repositório (não vão para o usuário) | código das skills |
| `tests/` | testes `unittest` (sem rede) | dados de usuário |
| `hooks/` | hooks do Claude Code | lógica de negócio |
| `.claude-plugin/`, `.codex-plugin/` | manifestos | outros JSON |

Nomes em minúsculas, sem espaços nem acentos. Uma skill = uma pasta autocontida. Dados do usuário nunca
entram no repositório: a memória mora em `~/.vejo-logo-aprendo/` e a config em `~/.config/vejo-logo-aprendo/.env`.

## Estrutura

- `skills/ver/` — motor de visão (download, quadros, transcrição, Gemini opcional), `platforms.py` (redes sociais) e `lote.py` (vários vídeos, perfis, playlists). Derivado de `claude-video/watch` (MIT, Bradley Bonanno).
- `skills/aprender/` — fluxo VER → EXTRAIR → LEMBRAR → CRONOGRAMA → aprovação → CONSTRUIR → EVOLUIR. Referências em `references/`.
- `skills/evoluir/` — `memoria.py`: técnicas, projetos, lições; TF-IDF, Beta-Bernoulli com decaimento, UCB.
- `tools/check_gavetas.py` — verificador da organização.
- `tests/` — `python -m unittest discover -s tests`.

## Regras

- Caminhos agnósticos de host: os SKILL.md resolvem `SKILL_DIR` como a pasta do SKILL.md lido; nunca `${CLAUDE_SKILL_DIR}`.
- `aprender` chama as irmãs por `${SKILL_DIR}/../ver` e `${SKILL_DIR}/../evoluir`: as três skills andam juntas.
- Frontmatter só com chaves Agent Skills: `name`, `description`, `license`, `allowed-tools`, `metadata`, `compatibility`.
- Versão igual em `metadata.version` dos três SKILL.md e nos dois `plugin.json` (o verificador confere).
- A memória guarda técnicas e resultados, nunca conteúdo: sem transcrições, links ou dados pessoais.
- Nada é construído pelo `/aprender` sem o cronograma aprovado.
- Nunca commitar chaves de API ou `.env`.
