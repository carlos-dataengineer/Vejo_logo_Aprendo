# Como o Vejo_logo_Aprendo aprende

O objetivo não é decorar vídeos: é **ficar melhor em transformar vídeos em projetos**. Por isso a memória guarda
três coisas — técnicas, projetos e lições — e nenhuma transcrição.

```mermaid
flowchart LR
    V[Vídeos assistidos] -->|extrair o COMO| T[(tecnicas.jsonl)]
    C[Cronograma] -->|aprovado / ajustado + motivo| P[(projetos.jsonl)]
    E[Projeto entregue] -->|nota 1–5 + técnicas usadas| P
    E -->|lições do processo| L[(licoes.jsonl)]
    T & P & L --> M{{Motor de recomendação}}
    M -->|briefing| N[Próximo cronograma]
    N --> C
```

## Os seis mecanismos

| # | Mecanismo | O que faz | Por que importa |
|---|---|---|---|
| 1 | **Recuperação TF-IDF + cosseno** | compara o objetivo novo com todas as técnicas e projetos (sem acento, sem stopwords) | traz o que é relevante, não tudo |
| 2 | **Beta-Bernoulli** | cada técnica tem `Beta(1+s, 1+f)`; a nota 1–5 vira sucesso fracionário `(nota−1)/4` | aprende o que funciona de verdade |
| 3 | **Decaimento por recência** | cada resultado pesa `0,5^(dias/120)` | o gosto e o nível mudam; o recente vale mais |
| 4 | **Exploração UCB** | bônus `0,15·√(2·ln N / (usos+1))` | técnica nova ganha chance de ser testada |
| 5 | **Fusão de duplicatas** | similaridade ≥ 0,72 reforça a técnica existente em vez de criar outra | memória enxuta; técnica repetida em vários vídeos = técnica núcleo |
| 6 | **Alertas de ajuste** | motivos de "ajustado" no cronograma, por tipo de projeto, com recência | o mesmo erro não volta ao próximo cronograma |

Pontuação final de uma técnica para um objetivo:

```
score = 0,55 · similaridade + 0,15 · [tipo combina] + 0,35 · sucesso_bayesiano + bônus_UCB
```

## Curva de maturidade

`memoria.py relatorio` mostra nota média, **nota do início vs. recente**, **taxa de aprovação de primeira** e o nível:

| Nível | Critério |
|---|---|
| iniciante | começo |
| praticante | ≥ 3 projetos avaliados, média ≥ 3,5 |
| avançado | ≥ 8 projetos, média ≥ 4,0 |
| mestre | ≥ 20 projetos, média ≥ 4,4 |

## Privacidade por construção

- Links são removidos de qualquer texto salvo; textos são cortados em 600 caracteres.
- Da origem, só fica o nome da plataforma.
- Tudo é local (`~/.vejo-logo-aprendo`), em JSONL legível; `esquecer`, `exportar` e `importar` dão controle total.
