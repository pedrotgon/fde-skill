# Preservação verificável do Notion

Leia antes de extrair, migrar ou declarar cobertura de páginas e bases. Segue o [contrato de dados](data-contract.md). Consulta pontual não exige exportação global.

## Alcance e método

Pedido de preservar tudo mantém todas as unidades em escopo. Lote piloto testa o método, sem reduzir o universo autorizado. Priorização 80/20 decide ordem, nunca descarte. Separe preservar a fonte de selecionar conhecimento útil para síntese.

Confira raiz, workspace, IDs de páginas, databases e data sources, acesso e destino. Nomes iguais não provam identidade; database ID e data source ID não são intercambiáveis. Busca global não prova pertencimento nem cobertura da raiz. Memórias históricas não comprovam estado atual.

Para uma cópia ampla, considere exportação nativa Markdown e CSV com subpáginas e arquivos. Confira opções reais, conteúdo do pacote e lacunas; ZIP não prova completude. HTML pode complementar quando comentários forem pertinentes. CSV não garante reconstrução de relações, fórmulas, vistas ou histórico. Preserve a exportação original, sem reescrita.

MCP/API pode coletar páginas, esquema e propriedades, complementar e conferir a exportação. Descubra as ferramentas realmente disponíveis; não prometa exportação ZIP por existir conector. Exportação administrativa é capacidade distinta, sujeita a plano e acesso. Não mude permissões nem solicite credenciais por conveniência.

## Cobertura exigida

1. Inventarie descendentes, bases e páginas referenciadas pertinentes, distinguindo filiação de relação externa. Em cada listagem, siga cursores até terminar. `has_more=true`, erro ou cursor ausente mantém pendência. Guarde respostas e cursores sem credenciais. Consulta filtrada cobre somente o filtro declarado.
2. Para cada página, preserve resposta-fonte, ID, URL, título, propriedades tipadas, relações por ID e versão observada. Corpo Markdown não substitui propriedades. Complete paginação de propriedades e blocos quando aplicável; título de página não prova leitura.
3. Confira `truncated`, `unknown_block_ids` e marcadores de conteúdo desconhecido. Busque subárvores faltantes ou blocos estruturados, conforme capacidade. Mesmo `truncated=false` pode coexistir com blocos não suportados. Falha, acesso negado e bloco incompatível nunca viram conteúdo vazio validado.
4. Relacione anexos e imagens: preservado com arquivo conferido, referência externa ou pendente. URL temporária não é arquivo preservado. Download só no alcance autorizado. Conteúdo externo, comentários, transcrições e histórico pertinentes têm cobertura própria; declare o que o método não entrega.
5. Compare por IDs o inventário esperado e os itens salvos, sem duplicatas ou colisões. Confira corpo salvo contra resposta-fonte, hashes, propriedades e relações. Se normalizar, preserve o bruto e registre a transformação; não troque símbolos em código como se fossem valores monetários.
6. Observe alterações entre coleta e conferência. Página ou esquema alterado reabre só os itens afetados; registre janela e versão. Contagens iguais não provam conjunto igual nem snapshot consistente.

## Conclusão e retomada

No destino autorizado, mantenha registro por ID: origem, método, versão, arquivo e hash, cursores encerrados, cobertura de corpo/propriedades/relações/anexos, conferência e pendências. Checkpoint avança apenas sobre unidades conferidas. Retomada processa faltantes ou alteradas, preservando versão anterior.

Declare esperado, salvo, conferido e pendente, com denominador e exclusões. Sem inventário confiável, cobertura é desconhecida. Sem conferir fontes e saídas, diga extraído, não validado. Existirem 13 arquivos ou aprovar um piloto não comprova fidelidade nem cobertura de outras bases. Pendência bloqueia a alegação de preservação integral; reporte entrega parcial.

Este contrato orienta o agente; não é trava automática nem garantia de risco zero. Validação de links e hashes não comprova compreensão. Conferir comportamento em uso continua necessário.

Fontes oficiais, consultadas em 03/10/2026: [exportação](https://www.notion.com/help/export-your-content) e [Markdown e lacunas](https://developers.notion.com/reference/retrieve-page-markdown). Reconfira capacidades ao executar.
