# Nomenclatura e notas

## Nomes

- Conteúdo humano: títulos claros, naturais e com espaços, como `Avaliação de agentes.md`.
- Arquivos técnicos estáveis: minúsculas com hífen, como `vault-map.md`.
- Datas: `AAAA-MM-DD Título`, quando a data ajuda a distinguir versões ou eventos.
- Preserve nomes de fontes, IDs, código e formatos que dependem de convenção.
- Não use underline em novos nomes humanos. Não renomeie legado em massa sem mapa de redirecionamento, atualização de links e verificação.
- O título deve explicar o conteúdo sem depender da pasta. Use `aliases` no YAML para nomes antigos ou variações úteis.

## Tipos de nota

- **Nota-fonte:** representa um livro, vídeo, reunião, conversa ou documento. Contém contexto, síntese, localizadores e módulos derivados.
- **Nota conceitual:** explica uma ideia reutilizável com suas próprias palavras e liga de volta às fontes.
- **Nota de projeto:** objetivo, estado datado, decisões, evidências e próximo passo.
- **MOC:** narrativa curta que orienta leitura e relações importantes.
- **Cartão de fonte:** nota Markdown no Mapa para um original do acervo autorizado. A camada inicial registra identidade, localização e lacunas; síntese exige leitura. Se uma nota-fonte já fizer esse trabalho, reutilize-a.

Use notas moleculares: mantenha contexto junto e extraia um módulo somente quando ele puder ser compreendido, ligado e reutilizado de forma independente. Para livros, preserve uma nota-fonte legível por partes ou capítulos e extraia conceitos relevantes. Um cartão pode ser a própria nota-fonte; não exija módulo vazio por capítulo.

Para conversas, use [contexto modular](context-memory.md). Conversas.md é índice; cada fonte conserva identidade e cobertura próprias. Memória.md e Aprendizados.md são entradas, não duplicatas dos módulos vigentes.

Áudio e fala de vídeos exigem [integral único e leitura modular](transcript-delivery.md): TXT completo, Markdown em partes quando necessário e nota principal com links.

## Relações

Crie links com motivo explícito no texto: fundamenta, contradiz, aplica, exemplifica, deriva de ou atualiza. Ligações automáticas por coincidência de termo são sugestões, nunca relações confirmadas.

O grafo global é diagnóstico auxiliar. Avalie navegação a partir do índice, backlinks locais, busca e capacidade de responder perguntas reais.

## YAML mínimo

```yaml
---
title: "Título natural"
type: "source | concept | project | moc | sidecar"
source: "URL, ID ou caminho relativo"
analysis_status: "indexed | described | understood | validated"
updated: "AAAA-MM-DD"
status: "current | historical | needs-review"
aliases:
  - "Nome anterior"
---
```

No corpo, localize afirmações por página, capítulo ou tempo. Omita campos desconhecidos e não invente prioridade ou responsabilidade.

Para conversas e memória, registre autorização e cobertura separadas da análise, conforme [conferência](capture-verification.md). `validated` não decorre de card, hash ou validação estrutural. `analyzed` legado exige revisão, sem equivalência automática.
