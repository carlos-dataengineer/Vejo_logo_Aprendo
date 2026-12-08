<div align="center">

<img src="assets/banner.svg" alt="Vejo_logo_Aprendo" width="100%"/>

# Vejo_logo_Aprendo

A Claude plugin that watches videos, picks up the method shown in them and uses it to build new projects.

[![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-plugin-7C3AED?logo=anthropic&logoColor=white)](#install)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-Codex_·_Cursor_·_Copilot-A78BFA)](#install)
[![Networks](https://img.shields.io/badge/YouTube_·_TikTok_·_Instagram_·_1000+_sites-F472B6)](docs/plataformas.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Português](README.md) · English

</div>

## Why I built it

I learn a lot from videos: YouTube tutorials, quick TikTok tips, reels where someone shows their process. But after watching, I still had to stop, take notes and turn that into something useful, and most of the time I never did.

So I built this plugin to let Claude watch the videos for me, understand the technique being shown and suggest a project based on it. That could be a skill, a plugin, an automation, a document, whatever fits best.

The name is Portuguese for "I see, therefore I learn", a play on Descartes.

## How it works

I paste the links and say what I want:

```text
/aprender https://www.tiktok.com/@creator https://youtu.be/abc https://instagram.com/reel/xyz
turn the method in these videos into a reusable skill
```

It watches the videos (key frames plus transcript), pulls out the techniques they have in common and, before building anything, sends me a plan split into topics. I can approve it, ask for changes or turn it down. Once I approve, it builds the project topic by topic, and at the end I rate it from 1 to 5.

```mermaid
flowchart LR
    A([Video links]) --> B[/ver<br/>frames and transcript/]
    B --> C[Extract techniques]
    M[(Memory)] -->|what worked before| D
    C --> D[Plan in topics]
    D --> E{Approved?}
    E -- adjust --> D
    E -- approve --> F[Build]
    F --> G[Rating and lessons] --> M
```

## It learns from its own history

Every project leaves a record: which techniques were used, whether the plan was approved on the first try or needed changes (and why), and the final rating. Next time, it checks that history before writing the plan. Techniques with good ratings come first, things I complained about before are already handled, and the same technique seen in different videos gets merged into one stronger entry.

Under the hood it is simple machine learning that runs locally in plain Python: TF-IDF retrieval, a Beta-Bernoulli success estimate per technique, recency weighting, UCB exploration and duplicate merging. It only stores techniques, decisions and ratings, never transcripts, links or personal data, in `~/.vejo-logo-aprendo/`. Details in [docs/aprendizado.md](docs/aprendizado.md).

## Supported sites

YouTube (including Shorts), TikTok, Instagram Reels, Facebook, Threads, X/Twitter, Kwai, LinkedIn, Pinterest, Reddit, Snapchat, Twitch, Vimeo, Dailymotion, Bilibili, Loom and Rumble, plus most other sites [yt-dlp](https://github.com/yt-dlp/yt-dlp) handles and local files. Profiles and playlists are processed as batches.

## Install

You need Python 3.10+, `ffmpeg` and `yt-dlp`.

```text
/plugin marketplace add carlos-dataengineer/Vejo_logo_Aprendo
/plugin install vejo-logo-aprendo@vejo-logo-aprendo
```

For Codex, Cursor, Copilot and other Agent Skills hosts:

```bash
npx skills add carlos-dataengineer/Vejo_logo_Aprendo -g
```

## Skills

| Skill | Use it to |
|---|---|
| `/aprender` | turn videos into a new project, with a plan you approve first |
| `/ver` | watch one video or a batch and ask questions about it |
| `/evoluir` | check progress, rate a delivery, record a lesson |

## Keeping things tidy

Everything has its own folder, and `tools/check_gavetas.py` fails the tests (locally and on GitHub) if a file ends up in the wrong place. Projects created by `/aprender` follow the same layout.

## Credits

The video-watching part (`/ver`) is built on top of [claude-video](https://github.com/bradautomates/claude-video) by Bradley Bonanno (MIT). I added social network support, batches, the plan-and-approve flow, the learning memory and the folder rule. MIT licensed.

If it helps you, a star goes a long way.
