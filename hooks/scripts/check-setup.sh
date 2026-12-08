#!/usr/bin/env bash
# Aviso apenas: a configuração de verdade fica no setup.py da skill /ver.
set -u
PLUGIN_DIR="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/../.." && pwd)}"
SETUP_SCRIPT="$PLUGIN_DIR/skills/ver/scripts/setup.py"
for interpreter in python3 python py; do
  if command -v "$interpreter" >/dev/null 2>&1 && "$interpreter" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; then
    if "$interpreter" "$SETUP_SCRIPT" --check >/dev/null 2>&1; then
      exit 0
    fi
    echo 'Vejo_logo_Aprendo: a configuração precisa de atenção. Use a skill /ver para checar ffmpeg, yt-dlp e o motor de transcrição.'
    exit 0
  fi
done
echo 'Vejo_logo_Aprendo: é preciso Python 3.10+. Instale o Python e use a skill /ver.'
exit 0
