# Notas com fonte e propósito

Para cada original em implantação, reuse nota Markdown ou crie cartão no Mapa. Conversas vazias seguem [contexto modular](context-memory.md), com disposição explícita sem nota obrigatória. Não duplique notas nem invente descrição. O cartão inicial pode conter apenas identidade, localização e a indicação de que ainda não foi analisado.

```yaml
---
title: "Título natural"
type: "sidecar"
source: "caminho canônico, URL ou ID"
vault_link: "atalho relativo, quando existir"
source_kind: "document | image | audio | video | data | conversation | other"
updated: "AAAA-MM-DD"
analysis_status: "indexed | described | understood | validated"
content_access: "metadata-only | partial | full"
aliases:
  - "Nome anterior"
---
```

O corpo traz uma síntese curta, fatos com página, aba ou tempo, limites e relações quando comprovados. `indexed` serve para localizar; não autoriza respostas sobre o conteúdo. `validated` exige conferência com a fonte. Imagens e vídeos exigem registrar visão, OCR ou transcrição. Áudio exige [texto integral e revisão](audio-transcription.md); cartão não substitui transcrição. Use seções claras, mantendo título e conteúdo juntos.

Use links relativos dentro do Vault quando funcionarem. Guarde também URL, ID ou caminho canônico para resolver a fonte quando o symlink falhar. Se nota e original convivem, a nota pode apontar diretamente ao anexo. Não duplique o original nem prometa preservar comentários ou histórico de um serviço por meio de exportação.

Para livros, vídeos e cursos, use uma nota-fonte navegável e módulos conceituais quando forem reutilizáveis. Capítulos e partes podem ser seções antes de virarem arquivos separados.

Para conversas relevantes, acrescente `source_id`, `provider`, `app`, `projects` e `areas`; relações são listas confirmadas, em bloco ou inline. O chat pode ligar várias entidades sem duplicar fonte; seu cartão segue [contexto modular](context-memory.md). Registre o lote e a cobertura analisada; [incremental](incremental.md) trata do checkpoint técnico. Captura posterior não altera fala histórica; notas indicam o que foi superado e por qual fonte. O índice preserva metadados, sem confirmar sozinho os vínculos.

Siga [nomenclatura e notas](naming-notes.md). Metadados e links automáticos são candidatos; relações confirmadas exigem sentido explícito.
