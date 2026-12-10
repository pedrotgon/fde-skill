# Contrato das cinco rodadas

Construir a skill é revisar instruções, scripts, testes e pacote. Executar as rodadas é usar o método no acervo autorizado.

Cada rodada usa a saída pertinente da anterior ou um equivalente já disponível. Rodar a FDE executa as cinco em sequência; pedido de uma rodada específica executa só ela. Cada rodada grava a saída no Mapa vigente e termina na parada do modo prova. Leia a rodada em curso e suas referências necessárias.

O [contrato de dados](data-contract.md) liga descoberta, extração, interpretação, notas e recuperação. 

## 1. Enquadrar

Entrada: pedido, limites declarados, índice/perfil pertinente quando acessível.
Ação: separar objetivo, escopo, fatos, inferências e lacunas; recuperar respostas conhecidas.
Saída: contexto mínimo confiável e próxima etapa. Interação segue [Q&A contínuo](qa-continuous.md); entrega técnica pode usar chat.
Parada: objetivo e limites suficientes para a próxima ação. Uma dúvida bloqueia apenas a ação que depende dela; perfil incompleto não exige entrevista.
Procedimento: [rodada 1](../rounds/01-perfil.md).

## 2. Mapear

Entrada: raízes/contas autorizadas e objetivo.
Ação: inventariar progressivamente, identificar formatos, equivalências e omissões.
Saída: mapa do alcance autorizado, lotes, cobertura observada, exclusões, riscos e arquivos para leitura.
Parada do lote: limite atingido, mantendo fila para retomada. Na implantação abrangente, conclua a descoberta de todas as raízes autorizadas; limite de lote não encerra a rodada nem reduz o alcance silenciosamente. Fonte inacessível permanece explícita.
Procedimento: [rodada 2](../rounds/02-varredura.md).

## 3. Ler e analisar

Entrada: arquivos selecionados, propósito e limites de leitura.
Ação: extrair evidências com localizadores, continuar cursores e verificar elementos relevantes.
Saída: fatos rastreáveis, cobertura por arquivo e lacunas de conteúdo/visual.
Parada: evidência suficiente para consulta pontual, declarando alcance. Conversas seguem [ciclo obrigatório](conversation-lifecycle.md): integral inicial, depois acréscimos e Markdown. Na implantação abrangente, fontes concluídas ou impedimentos explícitos. Inbox exige integral da versão atual e notas conferidas. Erro, truncamento ou fonte alterada não são leitura completa.
Procedimento: [rodada 3](../rounds/03-leitura.md).

## 4. Sintetizar e decidir

Entrada: evidências, objetivo, limites e estado vigente.
Ação: separar fatos de hipóteses, relacionar conteúdos, priorizar e resolver dúvidas materiais.
Saída: síntese proporcional; para organizar, proposta com origem, destino, efeito e exceções. Para retomar, Snapshot breve.
Parada: próxima ação clara e sustentada, ou decisão humana material pendente. Não cria documentos em modo análise.
Procedimento: [rodada 4](../rounds/04-sintese.md).

## 5. Aplicar e verificar

Entrada: ações e destinos concretamente autorizados, preservação necessária definida.
Ação: executar lotes, conferir efeitos e registrar resultado no local autorizado.
Saída: mudanças verificadas, pendências, evidências e ponto de retomada.
Parada: lote verificado ou falha que impeça ação dependente. Não sobrescreve colisões nem anuncia conclusão sem conferência.
Procedimento: [rodada 5](../rounds/05-organizacao.md).

## Continuidade entre rodadas e agentes

Reutilize nota de projeto/área ou módulo de estado existente: objetivo, escopo autorizado, último resultado verificado, pendências, dúvidas materiais, fontes e próxima ação. Persistência segue [memória](memory.md); perguntas seguem [protocolo](qa-protocol.md). Anotação não prova execução nem autoriza outra sessão.

Q&A contínuo (modo prova) permanece ativo entre rodadas. Dentro de uma rodada, ações autorizadas seguem sem confirmação. Entre rodadas, a parada é obrigatória: resultado gravado no Mapa, dúvidas da rodada em cards e resposta explícita do usuário antes da próxima. Sem dúvida, pergunte se pode seguir. Decisões usam cards viáveis. Aprofundamento recebe resposta pública, sem exigir pergunta artificial. Encerrado o escopo, entregue resultado sem perguntas artificiais; concluir trabalho não desativa o modo.

A [avaliação](evaluation.md) é uma esteira própria fora das rodadas, acionável conforme o pedido; não inicia toda FDE nem substitui o objetivo do trabalho. Registros relevantes alimentam essa esteira; registrar uma correção não comprova melhoria.
