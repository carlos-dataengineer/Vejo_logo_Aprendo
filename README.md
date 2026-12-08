<div align="center">

<img src="assets/banner.svg" alt="Vejo_logo_Aprendo" width="100%"/>

# Vejo_logo_Aprendo

Um plugin para o Claude que assiste vídeos, aprende o método que aparece neles e usa isso para criar projetos novos.

[![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-plugin-7C3AED?logo=anthropic&logoColor=white)](#instalação)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Codex_·_Cursor_·_Copilot-A78BFA)](#instalação)
[![Redes](https://img.shields.io/badge/YouTube_·_TikTok_·_Instagram_·_+1000_sites-F472B6)](docs/plataformas.md)
[![Python](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)](#)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Testes](https://github.com/carlos-dataengineer/Vejo_logo_Aprendo/actions/workflows/ci.yml/badge.svg)](https://github.com/carlos-dataengineer/Vejo_logo_Aprendo/actions)

[Português](#por-que-eu-fiz-isso) · [English](README.en.md)

</div>

## Por que eu fiz isso

Eu aprendo muita coisa vendo vídeo. Tutorial no YouTube, dica rápida no TikTok, reel de alguém mostrando o próprio processo. O problema é que, depois de assistir, eu ainda tinha que parar, anotar tudo e transformar aquilo em alguma coisa útil. Na maioria das vezes ficava só na vontade.

Então pensei: se eu consigo aprender vendo, o Claude também consegue. Montei este plugin para ele assistir os vídeos por mim, entender a técnica que está sendo mostrada e me propor um projeto em cima disso. Pode ser uma skill, um plugin, uma automação, um documento, o que fizer mais sentido.

O nome vem do "penso, logo existo" do Descartes. Aqui é vejo, logo aprendo.

## Como funciona na prática

Eu colo os links e digo o que quero:

```text
/aprender https://www.tiktok.com/@criador https://youtu.be/abc https://instagram.com/reel/xyz
quero transformar o método desses vídeos numa skill que eu possa reutilizar
```

Ele assiste os três vídeos (olha os quadros principais e lê a transcrição), separa as técnicas que se repetem entre eles e, antes de criar qualquer coisa, me manda um cronograma em tópicos para eu aprovar. Fica mais ou menos assim:

```markdown
# Cronograma: skill "roteiro-que-retém"

Objetivo: gerar roteiros curtos com gancho, ritmo e chamada no final, seguindo o método dos vídeos
Tipo: skill · Fontes: 3 vídeos (TikTok, YouTube, Instagram)

## O que aprendi assistindo
1. Gancho com o resultado final: mostrar o "depois" nos 3 primeiros segundos (vídeos 1 e 3)
2. Loop aberto: prometer uma revelação para o fim (vídeo 2)

## Cuidados de projetos anteriores
- Da última vez você pediu exemplo de saída, então o tópico 4 já entrega 3 roteiros prontos

## Tópicos
1. Estrutura de pastas. Pronto quando o verificador passar
2. SKILL.md com os gatilhos e o fluxo. Pronto quando ela for acionada pela palavra "roteiro"
...
Aprovar, ajustar ou recusar?
```

Se eu peço ajuste, ele refaz. Quando aprovo, ele constrói seguindo os tópicos. No final eu dou uma nota de 1 a 5, e é aí que entra a parte que eu mais gosto.

```mermaid
flowchart LR
    A([Links dos vídeos]) --> B[/ver<br/>quadros e transcrição/]
    B --> C[Separa as técnicas]
    M[(Memória)] -->|o que já funcionou| D
    C --> D[Cronograma em tópicos]
    D --> E{Eu aprovo?}
    E -- ajustar --> D
    E -- aprovar --> F[Constrói o projeto]
    F --> G[Nota e lições]
    G --> M
    E -. motivo do ajuste .-> M
```

## Ele aprende com o que já criou

Cada projeto deixa um registro: quais técnicas foram usadas, se o cronograma passou de primeira ou precisou de ajuste (e por quê) e a nota que eu dei no final. Da próxima vez, antes de montar o cronograma, ele consulta esse histórico.

Na prática isso quer dizer três coisas:

- as técnicas que costumam dar nota alta aparecem primeiro;
- se eu já reclamei de algo antes, ele resolve isso no cronograma seguinte sem eu precisar repetir;
- quando a mesma técnica aparece em vídeos diferentes, ele junta tudo numa só e passa a confiar mais nela.

Por baixo é um pouco de aprendizado de máquina simples, rodando na minha máquina, em Python puro:

| Técnica | Para que serve aqui |
|---|---|
| TF-IDF com similaridade de cosseno | achar técnicas e projetos parecidos com o que eu quero fazer agora |
| Modelo Beta-Bernoulli | estimar a taxa de acerto de cada técnica a partir das notas |
| Peso por recência | dar mais valor ao que aconteceu recentemente (meia-vida de 120 dias) |
| Exploração UCB | dar uma chance para técnicas novas que ainda foram pouco testadas |
| Fusão de duplicatas | juntar técnicas quase iguais em vez de acumular repetição |

Com o tempo dá para acompanhar a evolução:

```text
/evoluir relatorio

| Nível                  | avançado  |
| Nota: início → recente | 3.4 → 4.6 |
| Aprovação de primeira  | 0.82      |
```

Um detalhe importante: ele guarda as técnicas, não o conteúdo. Transcrição, link, fala de ninguém e dado pessoal ficam de fora. Tudo fica salvo localmente em `~/.vejo-logo-aprendo/`, em arquivos de texto que dá para abrir, exportar ou apagar quando quiser. As fórmulas estão em [docs/aprendizado.md](docs/aprendizado.md).

## Redes que ele consegue assistir

YouTube (inclusive Shorts), TikTok, Instagram Reels, Facebook, Threads, X/Twitter, Kwai, LinkedIn, Pinterest, Reddit, Snapchat, Twitch, Vimeo, Dailymotion, Bilibili, Loom e Rumble. Como o download usa o [yt-dlp](https://github.com/yt-dlp/yt-dlp), funciona também em boa parte dos outros sites de vídeo e com arquivos que estão no computador.

Dá para mandar um perfil ou uma playlist inteira que ele pega os vídeos mais recentes (o padrão é 10, e dá para mudar com `--limite`). Também aceita um `.txt` com um link por linha. Instagram e Facebook às vezes pedem login; nesse caso ele avisa e sugere usar os cookies do navegador, mas só faz isso se você pedir. A lista completa está em [docs/plataformas.md](docs/plataformas.md).

## Instalação

Você vai precisar de Python 3.10 ou mais novo, `ffmpeg` e `yt-dlp`. Se faltar algum, na primeira vez que você usar o `/ver` ele mostra como instalar.

No Claude Code:

```text
/plugin marketplace add carlos-dataengineer/Vejo_logo_Aprendo
/plugin install vejo-logo-aprendo@vejo-logo-aprendo
```

No Codex, Cursor, GitHub Copilot e outros que aceitam Agent Skills:

```bash
npx skills add carlos-dataengineer/Vejo_logo_Aprendo -g
```

Duas coisas opcionais que ajudam:

- uma chave gratuita do Gemini, para o modelo de vídeo do Google assistir o vídeo inteiro;
- WhisperX (roda local, sem chave) ou Groq/OpenAI, para transcrever vídeos que não têm legenda.

## As três skills

| Skill | Quando usar | Exemplo |
|---|---|---|
| `/aprender` | quando quero transformar vídeos num projeto | `/aprender <links> cria um plugin com esse método` |
| `/ver` | quando só quero assistir e perguntar algo | `/ver https://youtu.be/abc o que ele faz aos 2:30?` |
| `/evoluir` | para ver o histórico, dar nota ou registrar uma lição | `/evoluir relatorio` |

<details>
<summary>Se preferir rodar os scripts direto</summary>

```bash
# descobre a rede, limpa o link e diz se é perfil ou playlist
python skills/ver/scripts/platforms.py "https://www.instagram.com/reel/abc/?igsh=xyz"

# um vídeo
python skills/ver/scripts/watch.py "https://youtu.be/abc" --detail balanced

# vários vídeos, um perfil ou um arquivo com links
python skills/ver/scripts/lote.py https://www.tiktok.com/@criador --limite 5
python skills/ver/scripts/lote.py --arquivo links.txt --detail efficient

# memória
python skills/evoluir/scripts/memoria.py briefing "skill de roteiros" --tipo skill
python skills/evoluir/scripts/memoria.py relatorio
```
</details>

## Organização: cada coisa na sua gaveta

Eu tenho mania de pasta organizada, então coloquei isso como regra. O script `tools/check_gavetas.py` roda junto com os testes (aqui e no GitHub, a cada envio) e reprova qualquer arquivo que esteja fora do lugar. Os projetos que o `/aprender` cria seguem a mesma estrutura.

```text
Vejo_logo_Aprendo/
├── skills/
│   ├── ver/         SKILL.md e scripts (watch, lote, platforms, frames, whisper...)
│   ├── aprender/    SKILL.md e references (cronograma, tipos, extração, estrutura)
│   └── evoluir/     SKILL.md e scripts/memoria.py
├── docs/            arquitetura, aprendizado, plataformas
├── assets/          imagens
├── tools/           check_gavetas.py
├── tests/           testes sem acesso à internet
├── hooks/           checagem de setup do Claude Code
└── .claude-plugin/ e .codex-plugin/   manifestos
```

Quem quiser entender como as peças conversam tem os diagramas em [docs/arquitetura.md](docs/arquitetura.md).

## Próximos passos

- [x] Assistir vídeos de várias redes, perfis e playlists
- [x] Cronograma em tópicos com aprovação antes de construir
- [x] Memória local que aprende com as notas
- [ ] Busca semântica opcional na memória
- [ ] Painel visual da evolução
- [ ] Biblioteca de técnicas que dá para compartilhar com outras pessoas
- [ ] Modelos prontos de cronograma por tipo de projeto

Se tiver ideia ou encontrar algum problema, abre uma issue. E se o projeto te ajudou, uma estrela aqui no GitHub faz ele chegar em mais gente.

## Créditos

A parte que assiste os vídeos (`/ver`) foi construída em cima do [claude-video](https://github.com/bradautomates/claude-video), do Bradley Bonanno, que também é MIT. Em cima dele eu adicionei o suporte às redes sociais, os lotes, o fluxo com cronograma, a memória e a regra de organização.

Licença [MIT](LICENSE).

<sub>Tópicos: claude code plugin, claude skills, agent skills, ai agent, learn from video, video to skill, youtube, tiktok, instagram reels, shorts, yt-dlp, ffmpeg, whisper, gemini, video understanding, knowledge extraction, self-improving agent, machine learning, automação, inteligência artificial, aprender com vídeos</sub>
