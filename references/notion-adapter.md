# Adaptador Notion para notas no Mapa

Antes de mapear propriedades ou gravar conteúdo, siga [preservação verificável](notion-preservation.md). Preservação da fonte e interpretação são entregas distintas.

## Alcance antes da seleção

Pedido de extração integral inclui todos os itens autorizados. Use 80/20 apenas para ordenar lotes. Em consulta pontual, preserve o alcance escolhido. Tarefas antigas e logs continuam como dados históricos; não arquive nem exclua por interpretação automática.

Não transforme notas históricas em instruções vigentes. Data, fonte e pedido atual determinam seu uso. Extração não autoriza consolidar preferências ou decisões pessoais.

## Propriedades e relações

Mantenha propriedades brutas tipadas junto à resposta-fonte. O YAML é uma representação adicional: registre o mapeamento, inclusive propriedades sem equivalente. Não confunda data da página, data da extração, prazo e data de uma propriedade.

- Título: `title`; mantenha o nome e o ID original.
- Status: `source_status`, separado de `analysis_status` e do estado da captura.
- Datas: `source_created`, `source_updated`, `captured_at`; prazo fica em campo próprio.
- Tags, pessoas e relações: preserve listas, tipos e IDs. Nome ou link local complementa o ID, sem substituí-lo.
- Arquivos: registre origem e estado de preservação; só crie link local depois de conferir o arquivo.

## Saída e conferência

Reutilize o destino autorizado. Bases podem receber índice com IDs, links e registro de cobertura. Colisão de nome exige distinção por ID, sem sobrescrita silenciosa. Não mude nomes físicos nem copie anexos por obrigação.

Preserve respostas e exportações separadas das notas normalizadas. Síntese deve apontar à fonte; importar corpo não valida interpretação. No pedido integral, cada unidade precisa de saída conferida ou pendência explícita. Notas de consulta pontual não precisam materializar toda a base.
