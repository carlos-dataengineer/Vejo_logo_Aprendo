---
name: evoluir
description: Memória de aprendizado do Vejo_logo_Aprendo. Guarda técnicas (o COMO, nunca o conteúdo dos vídeos), o histórico de projetos criados, as decisões sobre cronogramas e as notas dos resultados, e usa recuperação TF-IDF, estatística Bayesiana com decaimento e exploração UCB para recomendar as melhores técnicas e alertar sobre erros já cometidos. Use quando o usuário quiser ver a evolução, o relatório de aprendizado, as técnicas campeãs, avaliar um projeto entregue, registrar uma lição, esquecer algo, exportar ou importar a memória.
license: MIT
allowed-tools: Bash, Read
metadata:
  version: "1.0.0"
---

# /evoluir — a memória que melhora a cada projeto

`SKILL_DIR` é a pasta deste SKILL.md. Tudo passa por um script de biblioteca padrão:

```bash
python3 "${SKILL_DIR}/scripts/memoria.py" <comando> ...
```

Os dados ficam em `~/.vejo-logo-aprendo/` (ou em `VLA_HOME`), fora do plugin, em três gavetas JSONL:
`tecnicas.jsonl`, `projetos.jsonl`, `licoes.jsonl`.

## Comandos

| Comando | Para quê |
|---|---|
| `onde` | mostra a pasta da memória |
| `tecnica '<json>'` | adiciona técnica ou lista de técnicas (`-` lê do stdin, ou passe um arquivo). Duplicatas (similaridade ≥ 0,72) reforçam a técnica existente |
| `projeto '<json>'` | registra um projeto novo e devolve o id `prj-…` |
| `cronograma <id> aprovado\|ajustado\|rejeitado [--motivo "..."]` | registra cada rodada de aprovação |
| `avaliar <id> <nota 1-5> [--tecnica tec-…] [--licao "..."]` | fecha o projeto com nota e lições |
| `licao "<texto>" [--tipo skill]` | lição avulsa sobre o processo |
| `briefing "<objetivo>" [--tipo T]` | markdown com técnicas recomendadas, projetos parecidos e cuidados |
| `recomendar "<objetivo>" [--tipo T] [-n 8]` | o mesmo em JSON |
| `relatorio` | curva de evolução: nível, notas, aprovação de primeira, técnicas campeãs |
| `esquecer <id>` | apaga um item |
| `exportar` / `importar <arquivo>` | backup e troca entre máquinas |

Formato de técnica (texto longo é cortado e links são removidos automaticamente):

```json
{"nome": "...", "categoria": "gancho", "descricao": "como fazer, no imperativo",
 "quando_usar": "...", "sinais": ["..."], "tipos": ["skill"], "plataforma": "youtube"}
```

## Como responder

- **"Como estou evoluindo?"** → rode `relatorio` e comente a tendência (nota início → recente, aprovação de primeira).
- **Avaliar** → peça a nota de 1 a 5 se o usuário não deu, e extraia 1–3 lições reutilizáveis da conversa.
- **Esquecer** → confirme o item com o usuário antes de apagar.

## Privacidade

Guarde só técnicas, decisões e notas. Nunca guarde transcrições, falas, links, nomes de pessoas
ou dados pessoais. Se o usuário pedir para guardar conteúdo, guarde a técnica que ele ilustra.
