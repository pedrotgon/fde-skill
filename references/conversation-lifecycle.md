# Conversas: integral, acréscimos e Markdown

Processar uma conversa identificada não amplia acesso ou escrita; invocar FDE não inicia captura. Use [blocos auditáveis](conversation-review.md), [conferência](capture-verification.md) e [contexto modular](context-memory.md).

## Escolher pela evidência de estado

1. **Sem integral comprovada:** examine toda a versão disponível, desde o início. Amostra, resumo, nota existente ou afirmação de outra IA não substituem análise integral. Revisão parcial retoma todos os intervalos restantes, sem perder lotes válidos. Falta de acesso não autoriza completar lacunas por inferência.
2. **Integral comprovada e mensagens novas:** interprete exclusivamente o acréscimo desde o último ponto conferido, incluindo usuário e IA. Reuse os Markdown como contexto anterior. Corrigir notas com base em mensagens novas não exige reanalisar o histórico intacto.
3. **Integral comprovada sem acréscimo:** responda e aprofunde pelos Markdown extraídos. Não repita processamento do original. Se a extração não sustentar a resposta, declare a lacuna. Reabra apenas evidências necessárias para reparar erro comprovado, conflito material ou mudança da fonte, indicando motivo e alcance.

Pedido explícito que limite o alcance prevalece; uma exceção parcial nunca recebe estado integral. Fonte vazia recebe disposição explícita, sem inventar nota ou recibo de execução.

## Identidade e cobertura

Antes de reutilizar estado, confira provedor, aplicativo, ID nativo ou identidade documentada, ramificação, versão e início/fim da exportação. Nome do arquivo não identifica conversa. Exportação sem prova de integridade cobre somente o arquivo fornecido; histórico omitido, anexos ou resultados inacessíveis permanecem desconhecidos.

O registro de continuidade liga fonte/versão, intervalos e prefixo SHA-256 aos recibos e Markdown conferidos. Inclua último localizador processado, últimas mensagens de usuário e IA quando presentes, pendências e próximo intervalo. Sem IDs, use localizadores estáveis da versão e declare o limite. O cursor de bytes não comprova identidade de mensagem.

Fixe uma versão durante o lote. Mensagem incompleta, fragmento truncado ou arquivo que mudou mantém a parte dependente pendente. Reúna fragmentos antes de concluir. Anexos e resultados públicos fazem parte da cobertura; declare ausências e exclua raciocínio privado. Cards exigem [perguntas, opções e respostas conferidas](conversation-cards.md), inclusive respostas em resultados de ferramentas.

## Atualização e recuperação

Use `conversation_review.py` também para os acréscimos. Commit genérico de `source_delta.py` não substitui os recibos de conversa. Verifique recibos e versões das notas antes de confiar no estado anterior; hashes conferem integridade, não significado. Não reinterprete o prefixo devolvido como contexto pelo leitor.

Prefixo editado, reduzido, reordenado ou identidade duvidosa invalida a atualização automática. Preserve o estado antigo, indique notas afetadas e replaneje conforme [incremental](incremental.md). Não reinicie silenciosamente nem trate mudança como mero acréscimo.

Um escritor por fonte/notas. Preserve cópia recuperável e confira escritas interrompidas. Edição autorizada de Markdown mantém cobertura histórica; registre nova versão, motivo e conferência ligada ao registro anterior. `finish` recusa nota alterada; use [reconferência da nota](note-revision.md) após verificar a correção. Preserve recibos antigos, sem reiniciar leitura da conversa intacta. Sem escrita autorizada, entregue no chat e declare ausência de checkpoint durável.

## Concluir sem falsa certeza

Separe cobertura técnica de fidelidade da extração. `finish` comprova o arquivo e recibos, não compreensão. Para concluir a análise, confira nota para fonte e fonte para nota: autoria, negação, condições, números, decisões, correções e destino de cada conteúdo relevante. Não descarte assunto apenas porque parece secundário. Sugestão da IA não vira escolha humana; sucesso alegado não prova execução.

Informe versão, alcance, cobertura, notas, conflitos e lacunas. Pendência material impede declarar a parte dependente validada, mesmo com cobertura técnica completa. Novas mensagens deixam as notas desatualizadas até a conferência do acréscimo. Avaliação mede casos observados; instruções e testes técnicos não garantem risco zero nem fidelidade universal.
