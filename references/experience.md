# Conversas, memória e avaliação integradas

Preserve evidências e use a [avaliação](evaluation.md) como esteira separada, acionável na mesma skill. Registro não comprova melhoria; reteste é necessário.

## Objetivo

Não refazer uma entrevista já respondida. Recuperar respostas, decisões, correções e resultados de conversas autorizadas e transformá-los em memória útil e casos de avaliação. Chats inacessíveis ficam pendentes.

Siga [conferência de captura](capture-verification.md): autorização, cobertura e fidelidade são independentes. Use [contexto modular](context-memory.md), sem replicar chats na memória global.

## Capturar e consolidar

1. Localize notas e fontes capturadas. Siga o [ciclo obrigatório](conversation-lifecycle.md): sem integral comprovada, conclua todos os intervalos; depois leia só mensagens novas e consulte Markdown. Preserve respostas e correções. Registre provedor, versão, fonte, localizador e cobertura; síntese não comprova leitura integral.
2. Separe escolhas/preferências declaradas, fatos verificáveis, resultados observados e hipóteses. O usuário é referência para sua escolha; fato documental precisa da fonte apropriada. A afirmação de sucesso de outra IA não comprova execução.
3. Reuse módulos do assunto e perguntas já respondidas. Registre alcance, data, decisão vigente e o que foi superado, sem eliminar proveniência. Uma preferência pessoal não vira regra global da skill nem autorização para outra conta.
4. Converta uma correção em caso: situação/pergunta, resposta conhecida quando houver, comportamento esperado, erros proibidos, evidência e estado. Antes do reteste, a correção está registrada, não resolvida. Não invente casos para atingir contagens citadas.
5. Confira as notas gravadas antes de avançar checkpoint. Elas são canônicas; JSON de casos é derivado, com links para notas/fontes e possibilidade de reconstrução.

## Antes de perguntar

Consulte o módulo do tema e os registros confirmados no mesmo alcance. Reuse respostas em vez de perguntar de novo. Candidate/unresolved não é resposta; superseded não é vigente. Conflitos exigem conferir falas e data; só depois pergunte a ambiguidade que permaneça material. Falta de acesso ao histórico não prova que a pergunta nunca foi respondida.

## Avaliar resultados

Um caso confirmado não é uma execução aprovada. Execute o pedido no agente com acesso equivalente e registre resposta/ação observada, localizador, executor, condição, data, revisor, tempo se medido e dimensões separadas: correção, evidência, completude, incerteza e autorização. Use aprovado, falhou ou desconhecido; ausência de resultado é não executado.

Compare as mesmas perguntas, fontes, versões, ferramentas e configurações, mudando apenas o fator sob teste quando possível. Inclua casos respondíveis, ausentes, conflitantes, históricos e não analisados. Repita para verificar consistência; uma amostra não prova qualidade em todo domínio. Falha crítica não é compensada por média de acertos. Avaliação por outra IA é auxílio, não gabarito infalível.

## Script de apoio

experience.py valida casos derivados, recupera decisões por tema/alcance exatos e agrega avaliações declaradas. Não acessa outros apps, não interpreta conversas automaticamente, não chama modelos nem atualiza notas sozinho. Recusa IDs duplicados, decisões ativas conflitantes e fatos confirmados sem indicação de conferência.

```sh
python experience.py validate /registros/casos.json
python experience.py lookup /registros/casos.json --topic limite-leitura --scope projeto-autorizado
python experience.py evaluate /registros/casos.json --runs /registros/execucoes.json --output /registros/avaliacao.json
```

Esquema de casos: fde-experience-1, cases. Campos: id, topic, scope, date, source, locator, kind, status, expected, prohibited. kind: decision/preference/correction/factual. status: confirmed/candidate/superseded/unresolved. Fato confirmado exige fact_checked; superado exige superseded_by existente.

Execuções: fde-evaluation-runs-1, runs. Campos: run_id, case_id, executor, condition, observed, evidence_locator, reviewer, date, scores, critical_failure; seconds opcional. scores contém correctness/evidence/completeness/uncertainty/authorization com pass/fail/unknown. Relatório sem execuções diz not_run; resultados refletem julgamentos registrados, sem avaliação semântica automática.
