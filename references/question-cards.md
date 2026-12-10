# Interfaces de perguntas

[Q&A contínuo](qa-continuous.md) define estado e espera. O [protocolo](qa-protocol.md) define resposta e pergunta. Este arquivo adapta o conteúdo às capacidades reais da ferramenta.

## Descobrir a ferramenta

No Codex, use somente ferramentas expostas e permitidas no modo atual. No Claude Code, AskUserQuestion precisa estar disponível. No Antigravity, confira o esquema da edição instalada. O nome ask_question não garante capacidade.

Não altere modo, configuração global ou verbosidade apenas para ativar Q&A. A skill não controla permanência, fechamento ou tempo de exibição dos cards.

## Preencher o bloco

Use o corpo ou campo de contexto nativo para responder à dúvida. Se o esquema do Antigravity só oferecer question e options, coloque resposta e pergunta necessária em question. Use options para os rótulos. Não invente campos.

Respeite finalidade, quantidade de opções e limites reais do esquema. Uma ferramenta restrita a esclarecimentos só pode ser usada quando houver esclarecimento real. Nesse caso, o protocolo determina como entregar a resposta sem ocultá-la.

A ferramenta pode incluir Other e pré-selecionar uma opção. Esses recursos não são controlados pela skill. Pré-seleção não é resposta. Não duplique o campo livre nativo.

## Esperar e recuperar

Ferramenta síncrona devolve o resultado na chamada. Ferramenta assíncrona devolve a resposta em evento posterior. Preserve a decisão enquanto executa trabalho autorizado independente.

Se não houver trabalho independente, encerre informando a pendência ou use espera permitida pelo ambiente. Nunca escolha após um prazo. Não prometa que o card permanecerá visível após encerrar o turno.

Se o card desaparecer, confira os eventos disponíveis. Sem evento, não afirme que o usuário cancelou ou enviou. Use a alternativa de texto prevista no protocolo. Não faça chamadas repetidas para forçar a interface.

## Ponte entre IDE e terminal

Confira se a ponte transporta pergunta, alternativas, estado e resposta. Mostrar só resumo de atividade não apresenta a pergunta completa.

Se a ponte não transportar submissão, indique onde o card pode ser respondido. Uma decisão explícita do usuário no chat também pode resolver a questão no mesmo alcance. Registre o canal real, sem alegar submissão nativa.

A ponte pode exibir o mesmo evento do IDE. Não crie um segundo card nem trate esse espelho como nova pergunta. Se não puder atualizar um card pendente, responda à dúvida no canal público permitido e preserve a decisão.

## Atividade pública

Explique finalidade, achado ou impedimento conforme [comunicação](communication.md). Resumo de ferramenta e raciocínio interno não substituem resposta pública. Configuração de extensão de resposta não garante clareza nem funcionamento do card. Alterar configurações exige capacidade comprovada e alcance autorizado.
