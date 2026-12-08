# Arquitetura

```mermaid
flowchart TB
    subgraph Usuario[Você]
      L[Links: YouTube, TikTok, Instagram, .txt, perfil]
      A{Aprovar cronograma?}
      N[Nota 1–5]
    end
    subgraph Ver[skills/ver]
      PL[platforms.py<br/>rede + URL limpa]
      LO[lote.py<br/>vários vídeos]
      W[watch.py]
      DL[download.py · yt-dlp]
      FR[frames.py · ffmpeg]
      TR[transcribe / whisper / WhisperX]
      GE[gemini.py opcional]
    end
    subgraph Aprender[skills/aprender]
      EX[Extrair técnicas]
      CR[Cronograma em tópicos]
      BU[Construir projeto]
    end
    subgraph Evoluir[skills/evoluir]
      ME[memoria.py]
      DB[(~/.vejo-logo-aprendo)]
    end
    L --> PL --> LO --> W
    W --> DL & FR & TR & GE
    W -->|quadros + transcrição| EX
    EX --> ME
    ME -->|briefing| CR --> A
    A -- ajustar --> CR
    A -- aprovar --> BU --> N --> ME
    ME <--> DB
```

## Sequência de uma sessão

```mermaid
sequenceDiagram
    actor U as Você
    participant C as Claude (/aprender)
    participant V as /ver
    participant M as /evoluir
    U->>C: /aprender 3 links do TikTok → "quero uma skill disso"
    C->>V: lote.py links
    V-->>C: quadros + transcrições
    C->>C: extrai técnicas (o COMO)
    C->>M: briefing "skill de ..." --tipo skill
    M-->>C: técnicas campeãs + cuidados aprendidos
    C->>U: Cronograma em tópicos
    U->>C: Ajustar: "faltou exemplo"
    C->>M: cronograma ajustado --motivo
    C->>U: Cronograma v2
    U->>C: Aprovar
    C->>C: constrói tópico a tópico
    C->>U: Entrega
    U->>C: Nota 5
    C->>M: tecnica + avaliar 5 + lições
```

## Decisões

- **Biblioteca padrão apenas** — instala em qualquer host de Agent Skills sem `pip install`.
- **Três skills, um plugin** — cada skill autocontida (Regra das Gavetas), `aprender` orquestra as irmãs.
- **Memória fora do plugin** — atualizar ou reinstalar o plugin nunca apaga o que foi aprendido.
- **Aprovação obrigatória** — o cronograma é o contrato; reduz retrabalho e gera o sinal de aprendizado.
