#!/usr/bin/env python3
"""Memória de aprendizado do Vejo_logo_Aprendo — só biblioteca padrão.

Guarda TÉCNICAS e RESULTADOS, nunca o conteúdo dos vídeos. Três gavetas (JSONL):

    tecnicas.jsonl   como transformar conteúdo em projeto (padrões reutilizáveis)
    projetos.jsonl   cada projeto criado: tipo, técnicas usadas, cronograma, nota
    licoes.jsonl     lições sobre o próprio processo de criação

Mecanismos de aprendizado (ver docs/APRENDIZADO.md):

1. Recuperação por TF-IDF + cosseno: acha técnicas e projetos parecidos com o objetivo novo.
2. Beta-Bernoulli com decaimento: cada técnica tem uma taxa de sucesso estimada a partir
   das notas dos projetos em que foi usada; resultados recentes pesam mais (meia-vida).
3. Exploração UCB: técnicas pouco testadas ganham um bônus para não serem esquecidas.
4. Fusão de duplicatas: técnica nova muito parecida com uma existente reforça a antiga.
5. Padrões de ajuste: os motivos dos ajustes pedidos nos cronogramas viram alertas
   preventivos para o próximo projeto do mesmo tipo.
6. Curva de maturidade: taxa de aprovação de primeira e nota média ao longo do tempo.

A pasta de dados é ~/.vejo-logo-aprendo (ou a variável VLA_HOME).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import unicodedata
import uuid
from collections import Counter, defaultdict
from pathlib import Path

TIPOS = ('skill', 'plugin', 'artefato', 'agente', 'automacao', 'app', 'documento', 'video', 'curso', 'outro')
CATEGORIAS = ('gancho', 'estrutura', 'narrativa', 'visual', 'didatica', 'retencao', 'arquitetura',
              'automacao', 'prompt', 'dados', 'qualidade', 'distribuicao', 'processo', 'outro')
STATUS_CRONOGRAMA = ('aprovado', 'ajustado', 'rejeitado')
MEIA_VIDA_DIAS = 120.0
LIMIAR_DUPLICATA = 0.72
MAX_TEXTO = 600
URL = re.compile(r'https?://\S+|www\.\S+', re.I)
STOP = set('''a o e é de da do das dos em no na nos nas um uma uns umas para por com sem que se ao aos à às
ou mais menos muito muita como quando onde qual quais isso esse essa este esta the of and to in for with on
is are be it an as at by from this that your you'''.split())


# ----------------------------------------------------------------- armazenamento

def home() -> Path:
    path = Path(os.environ.get('VLA_HOME') or Path.home() / '.vejo-logo-aprendo').expanduser()
    path.mkdir(parents=True, exist_ok=True)
    return path


def _file(nome: str) -> Path:
    return home() / f'{nome}.jsonl'


def carregar(nome: str) -> list[dict]:
    path = _file(nome)
    if not path.exists():
        return []
    itens = []
    for linha in path.read_text(encoding='utf-8').splitlines():
        linha = linha.strip()
        if linha:
            try:
                itens.append(json.loads(linha))
            except ValueError:
                print(f'[memoria] linha inválida ignorada em {path.name}', file=sys.stderr)
    return itens


def salvar(nome: str, itens: list[dict]) -> None:
    path = _file(nome)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(''.join(json.dumps(i, ensure_ascii=False) + '\n' for i in itens), encoding='utf-8')
    os.replace(tmp, path)


def agora() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def novo_id(prefixo: str) -> str:
    return f'{prefixo}-{uuid.uuid4().hex[:8]}'


def limpar_texto(texto: str | None) -> str:
    """Técnica, não conteúdo: tira links e corta textos longos (transcrições não entram)."""
    texto = URL.sub('', str(texto or '')).strip()
    texto = re.sub(r'\s+', ' ', texto)
    return texto[:MAX_TEXTO]


# ----------------------------------------------------------------- TF-IDF

def tokens(texto: str) -> list[str]:
    texto = unicodedata.normalize('NFKD', texto.lower())
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    return [t for t in re.findall(r'[a-z0-9]+', texto) if len(t) > 2 and t not in STOP]


def texto_tecnica(t: dict) -> str:
    return ' '.join([t.get('nome', ''), t.get('categoria', ''), t.get('descricao', ''),
                     t.get('quando_usar', ''), ' '.join(t.get('sinais', [])), ' '.join(t.get('tipos', []))])


def texto_projeto(p: dict) -> str:
    return ' '.join([p.get('titulo', ''), p.get('tipo', ''), p.get('objetivo', ''), ' '.join(p.get('licoes', []))])


class Indice:
    def __init__(self, documentos: list[str]):
        self.docs = [Counter(tokens(d)) for d in documentos]
        df = Counter()
        for doc in self.docs:
            df.update(doc.keys())
        n = max(1, len(self.docs))
        self.idf = {termo: math.log((1 + n) / (1 + f)) + 1 for termo, f in df.items()}
        self.vetores = [self._vetor(doc) for doc in self.docs]

    def _vetor(self, contagem: Counter) -> dict[str, float]:
        vetor = {t: (1 + math.log(c)) * self.idf.get(t, 1.0) for t, c in contagem.items()}
        norma = math.sqrt(sum(v * v for v in vetor.values())) or 1.0
        return {t: v / norma for t, v in vetor.items()}

    def similaridades(self, consulta: str) -> list[float]:
        q = self._vetor(Counter(tokens(consulta)))
        return [sum(q[t] * v.get(t, 0.0) for t in q) for v in self.vetores]


# ----------------------------------------------------------------- estatística

def peso_recencia(quando: str | None, hoje: dt.datetime | None = None) -> float:
    if not quando:
        return 1.0
    hoje = hoje or dt.datetime.now(dt.timezone.utc)
    try:
        data = dt.datetime.fromisoformat(quando)
    except ValueError:
        return 1.0
    if data.tzinfo is None:
        data = data.replace(tzinfo=dt.timezone.utc)
    dias = max(0.0, (hoje - data).total_seconds() / 86400)
    return 0.5 ** (dias / MEIA_VIDA_DIAS)


def estatisticas_tecnicas(tecnicas: list[dict], projetos: list[dict]) -> dict[str, dict]:
    """Posterior Beta(1+s, 1+f) por técnica; nota 1–5 vira sucesso fracionário (nota-1)/4."""
    stats = {t['id']: {'alfa': 1.0, 'beta': 1.0, 'usos': 0} for t in tecnicas}
    for p in projetos:
        nota = p.get('nota')
        if nota is None:
            continue
        sucesso = (float(nota) - 1) / 4
        peso = peso_recencia(p.get('avaliado_em') or p.get('criado_em'))
        for tid in p.get('tecnicas', []):
            if tid in stats:
                stats[tid]['alfa'] += sucesso * peso
                stats[tid]['beta'] += (1 - sucesso) * peso
                stats[tid]['usos'] += 1
    total = sum(s['usos'] for s in stats.values()) + 1
    for s in stats.values():
        media = s['alfa'] / (s['alfa'] + s['beta'])
        s['sucesso'] = round(media, 3)
        s['bonus'] = round(math.sqrt(2 * math.log(total + 1) / (s['usos'] + 1)) * 0.15, 3)
    return stats


def recomendar(objetivo: str, tipo: str | None = None, n: int = 8) -> dict:
    tecnicas, projetos, licoes = carregar('tecnicas'), carregar('projetos'), carregar('licoes')
    consulta = f'{objetivo} {tipo or ""}'
    stats = estatisticas_tecnicas(tecnicas, projetos)
    ranking = []
    if tecnicas:
        sims = Indice([texto_tecnica(t) for t in tecnicas]).similaridades(consulta)
        for t, sim in zip(tecnicas, sims):
            s = stats[t['id']]
            afinidade = 0.15 if tipo and tipo in t.get('tipos', []) else 0.0
            score = (0.55 * sim + afinidade) + 0.35 * s['sucesso'] + s['bonus']
            if sim > 0.02 or afinidade:
                ranking.append({'id': t['id'], 'nome': t['nome'], 'categoria': t.get('categoria'),
                                'descricao': t.get('descricao'), 'quando_usar': t.get('quando_usar'),
                                'similaridade': round(sim, 3), 'sucesso': s['sucesso'], 'usos': s['usos'],
                                'score': round(score, 3)})
    ranking.sort(key=lambda r: r['score'], reverse=True)

    parecidos = []
    if projetos:
        sims = Indice([texto_projeto(p) for p in projetos]).similaridades(consulta)
        for p, sim in sorted(zip(projetos, sims), key=lambda x: x[1], reverse=True)[:3]:
            if sim > 0.05:
                parecidos.append({'id': p['id'], 'titulo': p['titulo'], 'tipo': p.get('tipo'), 'nota': p.get('nota'),
                                  'licoes': p.get('licoes', []), 'similaridade': round(sim, 3)})

    return {'tecnicas': ranking[:n], 'projetos_parecidos': parecidos,
            'alertas': alertas(projetos, licoes, tipo), 'maturidade': maturidade(projetos)}


def alertas(projetos: list[dict], licoes: list[dict], tipo: str | None) -> list[str]:
    """Motivos de ajuste recorrentes viram cuidados preventivos (mais recentes pesam mais)."""
    motivos = Counter()
    for p in projetos:
        if tipo and p.get('tipo') != tipo:
            continue
        for evento in p.get('cronograma', []):
            for m in evento.get('motivos', []):
                motivos[m.strip().lower()] += peso_recencia(evento.get('quando'))
    saida = [f'Já pediram ajuste por: "{m}" ({c:.1f}×). Resolva isso antes de apresentar o cronograma.'
             for m, c in motivos.most_common(5) if c >= 0.5]
    for licao in sorted(licoes, key=lambda l: l.get('criado_em', ''), reverse=True):
        if not tipo or licao.get('tipo') in (None, '', tipo):
            saida.append(f"Lição: {licao['texto']}")
        if len(saida) >= 10:
            break
    return saida


def maturidade(projetos: list[dict]) -> dict:
    avaliados = [p for p in projetos if p.get('nota') is not None]
    com_cronograma = [p for p in projetos if p.get('cronograma')]
    primeira = [p for p in com_cronograma if p['cronograma'][0].get('status') == 'aprovado']
    metade = len(avaliados) // 2
    def media(lista):
        return round(sum(float(p['nota']) for p in lista) / len(lista), 2) if lista else None
    nivel = 'iniciante'
    n, m = len(avaliados), media(avaliados) or 0
    if n >= 3 and m >= 3.5:
        nivel = 'praticante'
    if n >= 8 and m >= 4.0:
        nivel = 'avancado'
    if n >= 20 and m >= 4.4:
        nivel = 'mestre'
    return {'projetos': len(projetos), 'avaliados': n, 'nota_media': media(avaliados),
            'nota_inicio': media(avaliados[:metade]) if metade else None,
            'nota_recente': media(avaliados[metade:]) if metade else None,
            'aprovacao_de_primeira': round(len(primeira) / len(com_cronograma), 2) if com_cronograma else None,
            'nivel': nivel}


# ----------------------------------------------------------------- operações

def adicionar_tecnica(dados: dict) -> dict:
    if not dados.get('nome') or not dados.get('descricao'):
        raise SystemExit('técnica precisa de "nome" e "descricao" (o COMO, não o conteúdo do vídeo).')
    categoria = dados.get('categoria', 'outro')
    if categoria not in CATEGORIAS:
        categoria = 'outro'
    nova = {'id': novo_id('tec'), 'nome': limpar_texto(dados['nome'])[:120], 'categoria': categoria,
            'descricao': limpar_texto(dados['descricao']), 'quando_usar': limpar_texto(dados.get('quando_usar')),
            'sinais': [limpar_texto(s)[:40] for s in dados.get('sinais', [])][:12],
            'tipos': [t for t in dados.get('tipos', []) if t in TIPOS],
            'origem': {'plataforma': limpar_texto(dados.get('plataforma'))[:30] or None},
            'criado_em': agora(), 'reforcos': 0}
    tecnicas = carregar('tecnicas')
    if tecnicas:
        sims = Indice([texto_tecnica(t) for t in tecnicas]).similaridades(texto_tecnica(nova))
        melhor = max(range(len(sims)), key=sims.__getitem__)
        if sims[melhor] >= LIMIAR_DUPLICATA:
            antiga = tecnicas[melhor]
            antiga['reforcos'] = antiga.get('reforcos', 0) + 1
            antiga['sinais'] = list(dict.fromkeys(antiga.get('sinais', []) + nova['sinais']))[:12]
            antiga['tipos'] = list(dict.fromkeys(antiga.get('tipos', []) + nova['tipos']))
            if len(nova['descricao']) > len(antiga.get('descricao', '')):
                antiga['descricao'] = nova['descricao']
            antiga['atualizado_em'] = agora()
            salvar('tecnicas', tecnicas)
            return {'acao': 'reforcada', 'id': antiga['id'], 'similaridade': round(sims[melhor], 3)}
    tecnicas.append(nova)
    salvar('tecnicas', tecnicas)
    return {'acao': 'criada', 'id': nova['id']}


def registrar_projeto(dados: dict) -> dict:
    if not dados.get('titulo'):
        raise SystemExit('projeto precisa de "titulo".')
    tipo = dados.get('tipo', 'outro')
    conhecidas = {t['id'] for t in carregar('tecnicas')}
    projeto = {'id': novo_id('prj'), 'titulo': limpar_texto(dados['titulo'])[:160],
               'tipo': tipo if tipo in TIPOS else 'outro', 'objetivo': limpar_texto(dados.get('objetivo')),
               'tecnicas': [t for t in dados.get('tecnicas', []) if t in conhecidas],
               'plataformas': [limpar_texto(p)[:30] for p in dados.get('plataformas', [])],
               'videos_assistidos': int(dados.get('videos_assistidos') or 0),
               'topicos_cronograma': int(dados.get('topicos_cronograma') or 0),
               'cronograma': [], 'licoes': [], 'nota': None, 'criado_em': agora()}
    projetos = carregar('projetos')
    projetos.append(projeto)
    salvar('projetos', projetos)
    return {'acao': 'registrado', 'id': projeto['id']}


def _achar(projetos: list[dict], pid: str) -> dict:
    for p in projetos:
        if p['id'] == pid:
            return p
    raise SystemExit(f'projeto {pid} não encontrado.')


def evento_cronograma(pid: str, status: str, motivos: list[str]) -> dict:
    if status not in STATUS_CRONOGRAMA:
        raise SystemExit(f'status deve ser um de {STATUS_CRONOGRAMA}.')
    projetos = carregar('projetos')
    p = _achar(projetos, pid)
    p.setdefault('cronograma', []).append({'status': status, 'motivos': [limpar_texto(m)[:120] for m in motivos],
                                           'quando': agora()})
    salvar('projetos', projetos)
    return {'acao': 'cronograma', 'id': pid, 'rodada': len(p['cronograma'])}


def avaliar(pid: str, nota: float, licoes: list[str], tecnicas: list[str]) -> dict:
    if not 1 <= nota <= 5:
        raise SystemExit('nota vai de 1 a 5.')
    projetos = carregar('projetos')
    p = _achar(projetos, pid)
    conhecidas = {t['id'] for t in carregar('tecnicas')}
    p['nota'] = nota
    p['avaliado_em'] = agora()
    p['licoes'] = list(dict.fromkeys(p.get('licoes', []) + [limpar_texto(l)[:240] for l in licoes if l.strip()]))
    p['tecnicas'] = list(dict.fromkeys(p.get('tecnicas', []) + [t for t in tecnicas if t in conhecidas]))
    salvar('projetos', projetos)
    return {'acao': 'avaliado', 'id': pid, 'nota': nota}


def adicionar_licao(texto: str, tipo: str | None) -> dict:
    licoes = carregar('licoes')
    item = {'id': novo_id('lic'), 'texto': limpar_texto(texto)[:240], 'tipo': tipo if tipo in TIPOS else None,
            'criado_em': agora()}
    licoes.append(item)
    salvar('licoes', licoes)
    return {'acao': 'licao', 'id': item['id']}


def esquecer(item_id: str) -> dict:
    for nome in ('tecnicas', 'projetos', 'licoes'):
        itens = carregar(nome)
        restantes = [i for i in itens if i.get('id') != item_id]
        if len(restantes) != len(itens):
            salvar(nome, restantes)
            return {'acao': 'esquecido', 'id': item_id, 'gaveta': nome}
    raise SystemExit(f'{item_id} não encontrado.')


# ----------------------------------------------------------------- saídas em markdown

def briefing_md(objetivo: str, tipo: str | None) -> str:
    r = recomendar(objetivo, tipo)
    m = r['maturidade']
    linhas = [f'## Briefing da memória — {tipo or "projeto"}', '',
              f"Nível: **{m['nivel']}** · projetos: {m['projetos']} · nota média: {m['nota_media'] or '—'} · "
              f"aprovação de primeira: {m['aprovacao_de_primeira'] if m['aprovacao_de_primeira'] is not None else '—'}", '']
    if r['tecnicas']:
        linhas += ['### Técnicas que mais combinam', '', '| Técnica | Categoria | Sucesso | Usos | Por quê |', '|---|---|---|---|---|']
        for t in r['tecnicas']:
            linhas.append(f"| {t['nome']} (`{t['id']}`) | {t['categoria']} | {t['sucesso']:.0%} | {t['usos']} | "
                          f"{(t['quando_usar'] or t['descricao'] or '')[:90]} |")
        linhas.append('')
    else:
        linhas += ['_Memória ainda vazia para este objetivo: este projeto vai ensinar as primeiras técnicas._', '']
    if r['projetos_parecidos']:
        linhas += ['### Projetos parecidos já feitos', '']
        for p in r['projetos_parecidos']:
            licao = f" — lição: {p['licoes'][0]}" if p['licoes'] else ''
            linhas.append(f"- {p['titulo']} ({p['tipo']}, nota {p['nota'] or '—'}){licao}")
        linhas.append('')
    if r['alertas']:
        linhas += ['### Cuidados aprendidos', ''] + [f'- {a}' for a in r['alertas']] + ['']
    return '\n'.join(linhas)


def relatorio_md() -> str:
    tecnicas, projetos, licoes = carregar('tecnicas'), carregar('projetos'), carregar('licoes')
    stats = estatisticas_tecnicas(tecnicas, projetos)
    m = maturidade(projetos)
    por_cat = Counter(t.get('categoria', 'outro') for t in tecnicas)
    por_tipo = defaultdict(list)
    for p in projetos:
        if p.get('nota') is not None:
            por_tipo[p['tipo']].append(float(p['nota']))
    linhas = ['# Vejo_logo_Aprendo — evolução', '', f"Pasta da memória: `{home()}`", '',
              '| Indicador | Valor |', '|---|---|',
              f"| Nível | **{m['nivel']}** |", f"| Técnicas | {len(tecnicas)} |", f"| Projetos | {m['projetos']} |",
              f"| Lições | {len(licoes)} |", f"| Nota média | {m['nota_media'] or '—'} |",
              f"| Nota: início → recente | {m['nota_inicio'] or '—'} → {m['nota_recente'] or '—'} |",
              f"| Aprovação de primeira | {m['aprovacao_de_primeira'] if m['aprovacao_de_primeira'] is not None else '—'} |", '']
    if por_cat:
        linhas += ['## Técnicas por categoria', ''] + [f'- {c}: {n}' for c, n in por_cat.most_common()] + ['']
    if por_tipo:
        linhas += ['## Nota média por tipo de projeto', '']
        linhas += [f'- {t}: {sum(v) / len(v):.2f} ({len(v)})' for t, v in sorted(por_tipo.items())] + ['']
    top = sorted(tecnicas, key=lambda t: (stats[t['id']]['sucesso'], stats[t['id']]['usos']), reverse=True)[:10]
    if top:
        linhas += ['## Técnicas campeãs', '']
        linhas += [f"- {t['nome']} — {stats[t['id']]['sucesso']:.0%} em {stats[t['id']]['usos']} uso(s)" for t in top]
    return '\n'.join(linhas) + '\n'


# ----------------------------------------------------------------- CLI

def _json_arg(valor: str | None) -> dict:
    if valor is None or valor == '-':
        texto = sys.stdin.read()
    elif Path(valor).is_file():
        texto = Path(valor).read_text(encoding='utf-8-sig')
    else:
        texto = valor
    dados = json.loads(texto)
    if not isinstance(dados, (dict, list)):
        raise SystemExit('esperava um objeto JSON (ou lista de objetos).')
    return dados


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog='memoria', description='Memória de aprendizado do Vejo_logo_Aprendo.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('onde', help='mostra a pasta da memória')
    s = sub.add_parser('tecnica', help='adiciona técnica(s): JSON objeto ou lista (arquivo, texto ou - para stdin)')
    s.add_argument('json', nargs='?')
    s = sub.add_parser('projeto', help='registra um projeto novo (JSON)')
    s.add_argument('json', nargs='?')
    s = sub.add_parser('cronograma', help='registra aprovação/ajuste/rejeição do cronograma')
    s.add_argument('projeto')
    s.add_argument('status', choices=STATUS_CRONOGRAMA)
    s.add_argument('--motivo', action='append', default=[])
    s = sub.add_parser('avaliar', help='dá nota 1–5 ao projeto entregue e registra lições')
    s.add_argument('projeto')
    s.add_argument('nota', type=float)
    s.add_argument('--licao', action='append', default=[])
    s.add_argument('--tecnica', action='append', default=[])
    s = sub.add_parser('licao', help='registra uma lição sobre o processo')
    s.add_argument('texto')
    s.add_argument('--tipo')
    s = sub.add_parser('recomendar', help='técnicas e alertas para um objetivo (JSON)')
    s.add_argument('objetivo')
    s.add_argument('--tipo')
    s.add_argument('-n', type=int, default=8)
    s = sub.add_parser('briefing', help='o mesmo que recomendar, em markdown para o cronograma')
    s.add_argument('objetivo')
    s.add_argument('--tipo')
    sub.add_parser('relatorio', help='curva de evolução em markdown')
    s = sub.add_parser('esquecer', help='apaga um item pelo id')
    s.add_argument('id')
    sub.add_parser('exportar', help='imprime toda a memória em JSON')
    s = sub.add_parser('importar', help='mescla um JSON exportado')
    s.add_argument('arquivo')
    a = ap.parse_args(argv)

    if a.cmd == 'onde':
        print(home())
    elif a.cmd == 'tecnica':
        dados = _json_arg(a.json)
        lista = dados if isinstance(dados, list) else [dados]
        print(json.dumps([adicionar_tecnica(d) for d in lista], ensure_ascii=False, indent=2))
    elif a.cmd == 'projeto':
        print(json.dumps(registrar_projeto(_json_arg(a.json)), ensure_ascii=False))
    elif a.cmd == 'cronograma':
        print(json.dumps(evento_cronograma(a.projeto, a.status, a.motivo), ensure_ascii=False))
    elif a.cmd == 'avaliar':
        print(json.dumps(avaliar(a.projeto, a.nota, a.licao, a.tecnica), ensure_ascii=False))
    elif a.cmd == 'licao':
        print(json.dumps(adicionar_licao(a.texto, a.tipo), ensure_ascii=False))
    elif a.cmd == 'recomendar':
        print(json.dumps(recomendar(a.objetivo, a.tipo, a.n), ensure_ascii=False, indent=2))
    elif a.cmd == 'briefing':
        print(briefing_md(a.objetivo, a.tipo))
    elif a.cmd == 'relatorio':
        print(relatorio_md())
    elif a.cmd == 'esquecer':
        print(json.dumps(esquecer(a.id), ensure_ascii=False))
    elif a.cmd == 'exportar':
        print(json.dumps({n: carregar(n) for n in ('tecnicas', 'projetos', 'licoes')}, ensure_ascii=False, indent=2))
    elif a.cmd == 'importar':
        dados = json.loads(Path(a.arquivo).read_text(encoding='utf-8-sig'))
        for nome in ('tecnicas', 'projetos', 'licoes'):
            atuais = carregar(nome)
            ids = {i['id'] for i in atuais}
            atuais += [i for i in dados.get(nome, []) if i.get('id') not in ids]
            salvar(nome, atuais)
        print(json.dumps({'acao': 'importado'}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    raise SystemExit(main())
