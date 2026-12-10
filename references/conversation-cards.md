# Cards são conteúdo da conversa

Obrigatório na [análise integral e nos acréscimos](conversation-lifecycle.md). Pergunta, alternativas e resposta humana são eventos públicos com valor de decisão, contexto e correção. Exclua raciocínio privado e credenciais. Captura segue o alcance autorizado.

## Localizar e associar

Não filtre a conversa apenas por mensagens comuns de usuário e IA. Descubra o esquema do provedor: perguntas podem estar nas chamadas de ferramentas; respostas humanas, nos resultados dessas chamadas. Leia somente campos públicos pertinentes.

No Antigravity observado, `ask_question` traz `args.questions` como lista ou JSON codificado numa string. A resposta pode aparecer num evento `GENERIC`, com `A1:` e horários, mesmo sem novo `USER_INPUT`. Reconfira o esquema da edição instalada. Não considere todo `GENERIC` uma fala humana nem suponha que a linha seguinte é a resposta: associe pelo ID de chamada/card ou vínculo comprovado na fonte. Sem vínculo confiável, mantenha resposta não associada e lacuna explícita.

Para cada card, preserve:
- ID nativo ou localizador estável, provedor e conversa/ramificação.
- Pergunta exata e todas as opções, com IDs, rótulos, descrições e indicação de recomendação quando disponíveis.
- Resposta enviada: escolha única/múltipla e texto livre exato, incluindo condições, negação e correção.
- Situação comprovada: respondido, pendente, pulado ou cancelado. Falha, expiração e ausência de resultado ficam explícitas; não invente resposta.
- Localizadores da pergunta e resposta, datas/horários disponíveis e contexto imediato necessário para interpretar o alcance.

Pré-seleção, recomendação, timeout e desaparecimento não são escolha humana. Campo selecionado sem evidência de envio não confirma resposta. Distingua proposta da IA, dúvida humana, autorização e ação executada.

## Interpretar sem perder valor

Extraia decisões e mudanças de escopo com fonte e condições. Exemplo: responder que quer começar pelos arquivos soltos define a ordem do primeiro lote, sem cancelar o restante do pedido integral. Perguntar qual é o plano não aprova notas nem movimentação. Uma escolha local não vira preferência global ou consentimento para dados sensíveis.

Avalie também a qualidade da interação: pergunta respondida pelas fontes, repetição, alternativas incompletas e aprovação solicitada antes de apresentar a proposta. Registre falha observável e efeito no trabalho; não atribua intenção, emoção ou diagnóstico sem evidência.

Tempo exibido como trabalho pode incluir espera por cards e ferramentas. Use horários públicos para distinguir espera de intervalo total; não chame o restante de tempo de pensamento nem infira qualidade pela duração.

## Cobertura e continuidade

Confronte cards identificados com perguntas completas, opções preservadas, respostas associadas e pendências. Relate esses denominadores, além da cobertura de mensagens. Sem opções ou resposta acessível, declare a lacuna; o resumo sozinho não comprova integral da fonte.

Card ainda pendente mantém sua resposta em aberto. Se o resultado chegar depois, capture e interprete a resposta mesmo quando associada a uma pergunta anterior ao checkpoint. Alguns provedores atualizam um evento antigo: confira a versão/prefixo e replaneje os intervalos afetados conforme [incremental](incremental.md), sem ignorar a alteração nem repetir todo o histórico intacto.

Na nota pertinente, preserve decisão, motivo declarado, condição e correção com localizadores. A nota-fonte ou registro autorizado mantém pergunta e alternativas para consulta. Evite duplicar a transcrição em memória. Sem escrita autorizada, entregue a conferência no chat.

## Produzir novas perguntas

Apresentação e preservação seguem a regra única de canal em [protocolo](qa-protocol.md). Preserve pergunta, alternativas, ID e resposta a partir dos eventos públicos, sem gerar uma cópia no chat por precaução. Registros adicionais exigem escrita autorizada; sem ela, mantenha a pendência no contexto. Falha visual usa o fallback do protocolo, sem criar outra decisão. Não prometa widget permanente.

Este contrato orienta a extração; `conversation_review.py` confere bytes e recibos, sem descobrir cards automaticamente nem provar compreensão. A fonte pública precisa ser preparada e conferida pelo leitor do provedor.
