# Q&A contínuo: estado da conversa

Ativar FDE mantém `qa_mode: active` na sessão. O modo preserva perguntas e respostas, sem exigir pergunta em toda interação. Leia o [protocolo](qa-protocol.md). Consulte [interfaces](question-cards.md) antes de usar uma ferramenta de perguntas.

## Estados separados

Mantenha no contexto a questão pendente, sua decisão dependente e a resposta explícita. Não crie arquivo apenas para isso. Apresentação do card, decisão e modo Q&A são estados diferentes.

Pedido suficiente permite executar. Faça uma pergunta somente quando faltar informação ou decisão que mude a próxima ação, ou quando o usuário pedir condução por perguntas. Não exija escolha para entregar uma explicação já possível.

## Ciclo

1. Recupere a pergunta do usuário e decisões já confirmadas.
2. Responda à dúvida conforme o protocolo. Só depois apresente uma escolha realmente necessária.
3. Aguarde envio explícito antes da ação dependente. Continue o trabalho independente autorizado.
4. Aplique a resposta no seu alcance. Se não houver nova decisão, execute ou entregue o resultado.

Silêncio, timeout, pré-seleção e card desaparecido não são resposta. Cancelamento comprovado encerra aquela apresentação, sem escolher uma opção. Não reabra automaticamente. Pausa suspende o fluxo. Só o pedido explícito do usuário para não rodar no modo prova desativa o modo. Concluir uma tarefa não o desativa.

Texto livre é interpretado pelo conteúdo. Pergunta preserva a decisão. Autorização explícita do usuário no chat pode resolver a decisão no mesmo alcance, mesmo sem clique no card. Não registre que houve submissão nativa se ela não ocorreu.

## Retomada e limites

Após compactação, recupere questão, estado e autorização. Sem registro persistido, não prometa memória entre sessões. Sem evento de interface, não afirme que o card está aberto ou fechado.

Mudança de instrução não comprova correção do agente. Instalação não comprova recarga por uma conversa aberta. Os casos em `tests/qa_continuous_cases.json` são critérios de avaliação, não execuções observadas.
