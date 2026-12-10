# Tratamento de dados: contrato FDE

Use para transformar fontes em informação útil, seja arquivo local, Drive, Notion, conversa ou outro canal autorizado. PARA organiza pela utilidade; não substitui ingestão, interpretação ou verificação. Notion exige [preservação verificável](notion-preservation.md), sem reduzir pedido integral a uma seleção 80/20.

## Resultado antes da coleta

Defina tarefa que os dados devem ajudar a concluir, fontes autorizadas, modo de leitura/escrita, destino e critério de aceitação. Reuse decisões existentes. Conector listado não prova acesso, arquivo sincronizado não prova download e construir a skill não executa o acervo.

## Caminho da fonte ao uso

1. **Descobrir:** inventário progressivo com raiz/conta, identidade estável, formato, versão, tamanho e omissões. Não transforme nomes, datas ou pontuação em importância confirmada.
2. **Extrair:** leia unidades localizáveis, mantendo cobertura e cursor. Preserve texto, tabelas, fórmulas/cache e elementos visuais como evidências diferentes. Formato não suportado ou falha fica pendente, nunca vazio validado. Fala exige [transcrição integral e revisão contra áudio](audio-transcription.md).
3. **Normalizar:** organize evidências num formato consultável, preservando fonte, localizador, método, versão e lacunas. Não altere silenciosamente datas, unidades, valores ou a fala histórica. Documentos Google e exportações têm identidades/papéis diferentes.
4. **Interpretar:** separe declaração, fato verificado, inferência e desconhecido. Resolva conflitos pela fonte e pela validade atual; mantenha a posição superada rastreável. Para decisões humanas, siga [Q&A](qa-protocol.md).
5. **Consolidar:** crie ou atualize notas proporcionais no Vault autorizado. Cartão localiza a fonte; síntese explica utilidade e limites; nota de projeto/área guarda decisão vigente e próxima ação. Reuse notas existentes. Conversas seguem [contexto modular](context-memory.md). Índices são derivados.
6. **Verificar:** confira afirmações contra localizadores, links, cobertura, integridade das operações e recuperação para uma tarefa real. Validar estrutura não valida compreensão.
7. **Retomar:** só avance um checkpoint após processar a evidência do lote e verificar a persistência autorizada. Fonte alterada exige rever notas afetadas; leitura incremental não atualiza a interpretação automaticamente.

## Identidade, qualidade e repetição

Use ID nativo quando disponível; para exportação local, registre identidade da fonte além do caminho. Mesmo nome/tamanho não prova duplicidade. Mesmo hash comprova bytes iguais, não permissão para apagar. Sincronização pode mostrar o mesmo original em dois lugares.

Antes de repetir uma escrita, confira estado da origem e destino. Não sobrescreva colisões. Preserve versão recuperável de notas alteradas e registre operação e verificação no local autorizado. Scripts que gravam saída dependem do escopo, mesmo quando sua entrada é somente leitura.

Cobertura separa: itens inventariados, texto extraído, conteúdo interpretado, revisão visual, notas registradas e fontes inacessíveis. Relate denominador e exclusões. Um lote parcial não vira acervo completo; um hash não prova verdade da síntese.

## Recursos do pacote

- `inventory.py` e `triage.py`: descoberta e ordem de revisão.
- `read_file.py`: evidências em lotes; [leitores](document-readers.md) explica cursor e limites.
- `source_delta.py`: planejar acréscimos em exportações UTF-8 e confirmar progresso já processado; [incremental](incremental.md) define o contrato.
- `build_vault_index.py`, `search_vault.py` e `audit_vault.py`: descoberta das notas e cobertura estrutural.
- `validate.py`: estrutura e links locais. Não verifica contas, URLs ou verdade das notas.

Sem script ou conector, use leitor nativo com o mesmo contrato e declare o limite. Não instale, exporte ou conecte outra conta por conveniência. Materiais acadêmicos compartilhados são somente leitura; saúde/finanças preservam o alcance específico. [Aceitação](acceptance.md) distingue ferramenta testada de implantação aprovada.
