# Tipos de projeto e o que cada um precisa

| Tipo | Quando escolher | Entregáveis mínimos |
|---|---|---|
| `skill` | um procedimento repetível que o agente executa | `SKILL.md` (frontmatter `name`, `description`), `scripts/`, `references/` |
| `plugin` | várias skills/hooks/comandos juntos para instalar | `.claude-plugin/plugin.json`, `marketplace.json`, `skills/`, README |
| `artefato` | página para ver ou usar (dashboard, guia visual, app web) | HTML único ou pasta com `index.html`, dados separados |
| `agente` | um papel especializado que decide sozinho | definição do agente, ferramentas permitidas, exemplos |
| `automacao` | tarefa agendada ou disparada por evento | script, configuração, log, instrução de rollback |
| `app` | software com interface e estado | `src/`, `tests/`, README de execução |
| `documento` | guia, manual, apostila, SOP | estrutura de seções, exemplos, checklist final |
| `video` | roteiro + edição inspirados na forma das referências | roteiro, decupagem, lista de assets, projeto de edição |
| `curso` | trilha de aprendizado em módulos | módulos, exercícios, gabarito, avaliação |

Escolha pelo uso final, não pelo formato do vídeo. Em dúvida entre dois tipos, pergunte no cronograma.

## Boas práticas que valem para todos
- Um README que explica em 30 segundos: o que é, para quem, como usar, exemplo.
- Exemplos de entrada e saída reais.
- Uma forma de testar (script, checklist ou exemplo resolvido).
- Nada de conteúdo copiado das referências: só a técnica.
