# Memória recuperável

## Estrutura

A memória global do cliente mantém um resumo curto e aponta para módulos duráveis. Reuse `memory.md` ou equivalente. Em projetos, áreas e recursos, aplique [contexto modular](context-memory.md): uma pasta e três entradas úteis, sem memória concorrente. Decisões locais não viram regras globais por inércia.

**Contexto** é a seleção temporária do pedido, da conversa e das fontes relevantes para a tarefa. **Memória** registra conhecimento, fatos, decisões e episódios com fonte e data. **Aprendizado** é uma regra reutilizável extraída desse registro, como uma preferência de comunicação confirmada. `memory.md` pode apontar para ambos, mas não transforma uma fala isolada em regra geral.

- **Agora:** objetivo atual, decisão vigente, pendência, ponto de retomada, data e fonte.
- **Aprendizados e preferências:** regras confirmadas que mudam a interação ou o método; registre a origem e o alcance.
- **Decisões:** escolha, motivo, alternativas e validade.
- **Episódios:** falha observada, correção e resultado do reteste.
- **Casos de teste:** perguntas reais e comportamento esperado.
- **Fila de dúvidas:** questão, motivo, dependências, evidência, estado e resposta explícita.

Módulos adicionais seguem a entrada vigente, sem duplicar conteúdo.

## Escrita

Antes de promover ou reutilizar uma decisão, aplique [conferência de captura](capture-verification.md). Aprovação de registro não comprova fidelidade nem vigência.

Registre fatos, inferências e desconhecidos separadamente. Informação que envelhece recebe data e fonte. Uma prioridade vencida vira histórica ou `needs-review`; nunca permanece ativa por inércia.

Guarde registros úteis a decisões futuras. Extraia um aprendizado apenas quando a preferência for confirmada ou a falha tiver evidência e reteste; indique se vale para uma pessoa, projeto ou para a FDE. Não grave segredos nem detalhes desnecessários.

Ao analisar uma conversa autorizada, examine também as falas intermediárias do usuário, não só o pedido inicial e a conclusão. Uma reclamação ou correção pode revelar falha observada, consequência e risco. Preserve a fala na fonte, registre na memória apenas a síntese rastreável e diferencie dor declarada de hipótese de mitigação. Mudança de posição não apaga o registro anterior: marque o que foi superado, por qual fala e quando.

Conversas seguem [ciclo](conversation-lifecycle.md): integral comprovada, depois acréscimos e consultas pelos Markdown. Checkpoint registra progresso, nota guarda interpretação. Cursor não valida memória; confira a nota salva.

A captura alimenta memória e avaliação pelo [fluxo de experiências](experience.md). Antes de perguntar, recupere respostas confirmadas do mesmo tema e alcance. Uma correção do usuário entra primeiro como caso de teste. Só marque como resolvida após recuperação e resposta passarem novamente.

## Retomada

Entre chats, só o registro efetivamente salvo no Mapa autorizado fica disponível a outro agente com acesso. Ao encerrar trabalho com escrita autorizada, atualize a nota vigente com resultado verificado, pendências, dúvidas e próxima ação; não duplique a mesma fila em vários arquivos. Sem escrita, entregue o ponto de retomada no chat e diga que ele não foi persistido. Um novo chat não herda automaticamente transcrição, ferramentas, permissões nem respostas fora desse registro.

Em “por onde paramos?” ou retomada equivalente, siga o [Snapshot Estratégico](strategic-snapshot.md), com apresentação proporcional ao pedido. Abra `index.md`, leia Agora e carregue só módulos e cartões do tema. Consulte fonte original quando atualidade ou decisão exigir. Use registro de execução para ações; memória não prova que uma migração ocorreu.

Toda dúvida material ainda sem resposta permanece ligada ao tema/cartão, à decisão que afeta, à dependência e ao estado. Resolva por evidência antes de perguntar; siga o [protocolo de perguntas](qa-protocol.md). Não reabra questão respondida sem conflito ou mudança comprovados.

Memória não amplia autorização. Falta de acesso não prova primeiro uso. Não varra todo o acervo para responder a uma questão localizada.

## Banco e busca

Markdown é a fonte canônica. Índices, SQLite, vetores e grafos são derivados. Só os adote quando casos medidos justificarem custo e complexidade. Consulte [recuperação](retrieval.md) e [avaliação](evaluation.md).
