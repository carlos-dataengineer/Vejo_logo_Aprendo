#!/usr/bin/env python3
"""Regra das Gavetas: cada partição na sua gaveta.

Confere a organização do repositório e falha (exit 1) se algo estiver fora do lugar.
Roda nos testes e no CI. Uso: python tools/check_gavetas.py [raiz]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ_PERMITIDA = {
    # arquivos
    'README.md', 'README.en.md', 'LICENSE', 'CHANGELOG.md', 'AGENTS.md', 'CLAUDE.md', 'CONTRIBUTING.md',
    '.gitignore', '.gitattributes', '.skillignore',
    # gavetas
    '.claude-plugin', '.codex-plugin', '.github', '.git', 'assets', 'docs', 'hooks', 'skills', 'tests', 'tools',
}
# gaveta -> extensões aceitas (None = qualquer)
GAVETAS = {
    'assets': {'.svg', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico'},
    'docs': {'.md'},
    'tests': {'.py'},
    'tools': {'.py', '.sh'},
    'hooks': {'.json', '.sh'},
    '.claude-plugin': {'.json'},
    '.codex-plugin': {'.json'},
}
SKILL_SUBPASTAS = {'scripts': {'.py', '.sh'}, 'references': {'.md'}, 'assets': None}
IGNORAR = {'.git', '__pycache__', '.pytest_cache', '.venv', 'dist'}
CHAVES_FRONTMATTER = {'name', 'description', 'license', 'allowed-tools', 'metadata', 'compatibility'}
NOME = re.compile(r'^[a-z0-9][a-z0-9._-]*$')


def arquivos(pasta: Path):
    for p in sorted(pasta.rglob('*')):
        if p.is_file() and not any(parte in IGNORAR for parte in p.parts):
            yield p


def frontmatter(texto: str) -> tuple[dict, str | None]:
    m = re.match(r'^---\n(.*?)\n---\n', texto, re.S)
    if not m:
        return {}, None
    chaves, versao = {}, None
    for linha in m.group(1).splitlines():
        if linha and not linha.startswith(' ') and ':' in linha:
            k, v = linha.split(':', 1)
            chaves[k.strip()] = v.strip()
        mv = re.match(r'\s+version:\s*"?([^"]+)"?', linha)
        if mv:
            versao = mv.group(1)
    return chaves, versao


def checar(raiz: Path) -> list[str]:
    erros: list[str] = []
    for item in raiz.iterdir():
        if item.name not in RAIZ_PERMITIDA and item.name not in IGNORAR:
            erros.append(f'raiz: "{item.name}" não tem gaveta. Mova para docs/, assets/, tools/, tests/ ou skills/.')

    for gaveta, exts in GAVETAS.items():
        pasta = raiz / gaveta
        if pasta.is_dir():
            for f in arquivos(pasta):
                if exts and f.suffix.lower() not in exts:
                    erros.append(f'{f.relative_to(raiz).as_posix()}: "{f.suffix}" não pertence à gaveta {gaveta}/.')

    versoes = {}
    skills = raiz / 'skills'
    for skill in sorted(p for p in skills.iterdir() if p.is_dir()) if skills.is_dir() else []:
        rel = skill.relative_to(raiz).as_posix()
        md = skill / 'SKILL.md'
        if not md.is_file():
            erros.append(f'{rel}: falta SKILL.md.')
            continue
        chaves, versao = frontmatter(md.read_text(encoding='utf-8'))
        if chaves.get('name') != skill.name:
            erros.append(f'{rel}/SKILL.md: name "{chaves.get("name")}" deve ser igual ao nome da pasta.')
        if not chaves.get('description'):
            erros.append(f'{rel}/SKILL.md: falta description.')
        extras = set(chaves) - CHAVES_FRONTMATTER
        if extras:
            erros.append(f'{rel}/SKILL.md: chaves fora do padrão Agent Skills: {sorted(extras)}.')
        versoes[f'{rel}/SKILL.md'] = versao
        for item in skill.iterdir():
            if item.name == 'SKILL.md' or item.name in IGNORAR:
                continue
            if item.is_file():
                erros.append(f'{rel}/{item.name}: arquivo solto; use scripts/, references/ ou assets/.')
            elif item.name not in SKILL_SUBPASTAS:
                erros.append(f'{rel}/{item.name}/: subgaveta desconhecida ({", ".join(SKILL_SUBPASTAS)}).')
            elif SKILL_SUBPASTAS[item.name]:
                for f in arquivos(item):
                    if f.suffix.lower() not in SKILL_SUBPASTAS[item.name]:
                        erros.append(f'{f.relative_to(raiz).as_posix()}: "{f.suffix}" não pertence a {item.name}/.')

    for f in arquivos(raiz):
        rel = f.relative_to(raiz)
        if rel.parts[0] in ('.git', '.github') or f.name in RAIZ_PERMITIDA or f.name == 'SKILL.md':
            continue
        if not NOME.match(f.name):
            erros.append(f'{rel.as_posix()}: nome deve ser minúsculo, sem espaço nem acento.')

    for manifesto in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
        p = raiz / manifesto
        if p.is_file():
            versoes[manifesto] = json.loads(p.read_text(encoding='utf-8')).get('version')
    if len(set(versoes.values())) > 1:
        erros.append('versões diferentes: ' + ', '.join(f'{k}={v}' for k, v in versoes.items()))
    return erros


def main() -> int:
    raiz = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    erros = checar(raiz)
    if erros:
        print('Regra das Gavetas: ' + str(len(erros)) + ' problema(s)')
        for e in erros:
            print(' - ' + e)
        return 1
    print('Regra das Gavetas: tudo na sua gaveta.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
