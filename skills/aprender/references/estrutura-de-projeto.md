# Regra das Gavetas para projetos novos

**Cada partição na sua gaveta.** Todo projeto criado pelo /aprender nasce assim:

```
<projeto>/
├── README.md          o que é, como usar, exemplo
├── docs/              explicações longas, decisões, guias
├── src/ ou skills/    código ou skills (uma pasta por skill)
├── scripts/           utilitários de linha de comando
├── assets/            imagens, ícones, áudio
├── tests/             testes e exemplos verificáveis
└── exemplos/          entradas e saídas de demonstração
```

1. Nada solto na raiz além de README, LICENSE, CHANGELOG e manifestos.
2. Uma gaveta, um tipo de coisa: imagem não mora em `docs/`, script não mora em `assets/`.
3. Arquivos temporários ficam fora do projeto (pasta temporária do sistema).
4. Nomes em minúsculas, com hífen, sem espaço.
5. Se uma gaveta passar de ~15 arquivos, divida em subgavetas por assunto.
6. Gaveta vazia não é criada: só as que o projeto usa.
