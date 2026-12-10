# Rodada 5 · aplicar e conferir

Entrada, saída e condição de parada: [contrato das rodadas](../references/round-contract.md).

Leia [PARA](../references/para.md), [Vault](../references/vault.md), a proposta aprovada e [notas](../references/sidecar-yaml-spec.md). A autorização da conversa continua válida; não pergunte novamente para cada arquivo do mesmo lote. Se alvos/efeitos materiais não estiverem definidos, apresente-os antes de agir.

Leia também [execução por lotes](../references/organization-memory.md) antes de migrar ou organizar.

1. Reutilize o PARA e o Mapa existentes. Em estrutura nova, crie somente as categorias necessárias: 1 Projects, 2 Areas, 3 Resources e 4 Archives. Inbox e backup são apoios opcionais. Use Mapa como nome do acervo de Pedro. Não crie 5 Vault nem Mapa aninhado. Nomes legados só mudam com autorização e atualização de links.
2. Se foi solicitada cópia antes da organização, conclua e verifique a cópia primeiro. Dentro de 99 Backup, use a data real da captura YY-MM-DD; não invente datas históricas. Preserve a estrutura completa solicitada, inclusive arquivos ocultos autorizados. O inventário padrão omite itens: não serve como manifesto completo de backup.
3. Para cópias locais dentro do limite autorizado, confira caminhos relativos, contagens, bytes e SHA-256 em origem/destino. Acima do teto de 200 MB, não abra para hash: deixe verificação de conteúdo pendente e não declare cópia integralmente verificada por metadados. Reporte metadados/permissões não preservados. Para documentos nativos em nuvem, use cópia nativa/IDs e verificação própria do serviço; uma exportação não é cópia idêntica.
4. Antes de sair do Inbox, execute acervo.py check e recuse movimentação se falhar. Exige análise integral da versão atual e notas conferidas; ver [critério de saída](../references/acervo-pipeline.md). O check não move arquivos nem prova compreensão. Trabalhe em lotes pequenos, com origem, destino e resultado registrados no local autorizado. Não sobrescreva colisões. Não apague original ou “duplicata” para resolver incerteza. Pasta autorizada para remoção somente se vazia: confira filhos, inclusive ocultos, imediatamente antes.
5. Crie notas proporcionais: fonte e localizador, conclusão útil e links. Para conversas, use [contexto modular](../references/context-memory.md), reutilizando memória global e entradas locais. Não crie pastas vazias ou mova originais como condição de captura. Perfil do cliente fica no seu Vault, nunca dentro da skill distribuída. Use uma nota de entrada por projeto de código, módulos úteis ligados a ela e até 4.400 caracteres por Markdown.
6. Execute validate.py VAULT e confira o que ele não cobre: links de nuvem, wikilinks ambíguos, permissões e amostras do conteúdo. Para cada movimento, mantenha o caminho anterior para reversão. Não declare rollback automático: mudanças concorrentes podem impedir voltar.

Só anuncie concluído após verificar o resultado. Relate mudanças concretas, itens pendentes e limites. Em implantação por fontes, registre o resultado e a aprovação conforme [aceitação](../references/acceptance.md); teste técnico não substitui satisfação do cliente. Uma falha de cópia interrompe a movimentação dependente; não continue como se o backup existisse.

## Entrega e continuidade

Confira uma tarefa representativa com as notas gravadas: partir do índice, recuperar conclusão com fonte e reconhecer uma lacuna. Registre executor, resultado observado e limites; essa demonstração não prova portabilidade universal. Preserve evidências para a [esteira de avaliação](../references/evaluation.md), acionável separadamente para comparar versões e retestar falhas.

Atualize o estado existente com ações concluídas, verificações, pendências e próxima ação. Diferencie revisão da skill, aplicação no acervo, teste técnico, avaliação comportamental e aceitação humana. Encerramento do lote não equivale ao encerramento de todo o alcance. Autorização de revisão da skill não autoriza movimentar o acervo.
