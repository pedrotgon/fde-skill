# Conversa inteira por blocos auditáveis

Siga o [ciclo](conversation-lifecycle.md): integral inicial, depois só mensagens novas. Reuse [conferência](capture-verification.md) e [síntese fiel](synthesis.md).

## Preparar a fonte

Localize a conversa autorizada. Obtenha falas visíveis, [cards completos](conversation-cards.md) e ações/resultados pertinentes. Não solicite nem exporte raciocínio privado. Logs nativos com campos privados exigem seleção dos campos visíveis antes do leitor textual; não use o JSONL bruto como se fosse uma exportação pública.

Registre origem, ID, versão, início/fim e método da exportação. Registre filtros de eventos técnicos, mensagens inacessíveis e saídas truncadas. Cobrir um arquivo não demonstra que ele contém todo o chat. Sem comprovar a integridade da exportação, a cobertura do histórico original permanece desconhecida.

A fonte não é alterada. Escolha caminhos autorizados para plano, estado JSON e registros de revisão. Em modo somente análise, não grave estado; entregue cobertura e pendências no chat.

## Ler e retomar

`scripts/conversation_review.py` reaproveita source_delta.py e recusa cursores sem revisão. Limite de entrada: 200 MB na convenção binária. Acima disso, informe não analisado e encaminhamento; não fragmente para contornar o teto sem decisão explícita sobre o novo escopo.

1. Execute `plan`. O lote contém seções ordenadas com linha, intervalo e hash. O padrão limita a 12.000 caracteres e 100 unidades; ajuste à capacidade real do executor. Não confunda caractere com token.
2. Leia todas as seções. Se ferramenta/contexto truncar a resposta, reduza o lote e repita antes de confirmar. Reúna fragmentos de mensagens longas e suas condições antes de concluir.
3. Registre síntese factual do lote, decisões, correções, conflitos e lacunas com localizadores. Use [contexto modular](context-memory.md) para distribuir assuntos e manter rastreabilidade; não crie uma nota para cada mensagem. Mantenha ligações entre partes e um resumo de continuidade.
4. Compare nota com fonte e fonte com nota. Grave notas autorizadas e um registro JSON novo do lote. Conteúdo sem utilidade recebe motivo, não desaparece silenciosamente.
5. Execute `commit` com plano e registro. Só então peça o próximo lote. Não pule blocos por nome, resumo anterior ou impressão de irrelevância. Uma interrupção sem commit mantém o lote pendente.
6. Ao fim, execute `finish`. Faça também conferência entre lotes: correções tardias podem superar decisões iniciais. Atualize módulos derivados e compare instruções atuais antes de promover memória.

## Registro obrigatório do lote

JSON com schema_version `fde-conversation-receipt-1`, plan_id do plano, reviewed_sections copiado de required_sections após exame, summary não vazio, uncertainties/conflicts/source_gaps como listas explícitas e notes como lista.

Cada nota: path, sha256 do conteúdo salvo e locator. disposition `notes_updated` exige notas; `no_relevant_content` exige reason e notes vazio. Resumo e notas são resultados auditáveis, não transcrição do raciocínio interno.

```sh
python "FDE/scripts/conversation_review.py" plan "CHAT.txt" --source-id "chat-123" --state "ESTADO.json"
python "FDE/scripts/conversation_review.py" commit "PLANO.json" --state "ESTADO.json" --receipt "REVISAO-001.json"
python "FDE/scripts/conversation_review.py" finish "CHAT.txt" --source-id "chat-123" --state "ESTADO.json"
```

Salve plan completo no PLANO.json autorizado; preserve registros antigos.

## O que a trava assegura

Recusa seções ausentes/reordenadas, cursor legado, lacunas nos intervalos, fonte alterada, notas/registros ausentes ou modificados e fechamento antes do fim. Fonte com lacunas declaradas bloqueia cobertura integral. Alterações exigem replanejar; mudanças no prefixo exigem rever dependências e reiniciar explicitamente.

`coverage_complete` cobre somente os bytes da exportação fornecida. Pendências semânticas continuam listadas. `finish` não promove analysis_status nem aprova memória. Hashes e registros são evidência técnica, não prova de que um modelo entendeu ou relatou tudo honestamente. O agente pode desobedecer à skill; a conclusão precisa exibir o resultado da trava e a conferência de conteúdo, sem prometer impossibilidade de erro.

Nota corrigida após o último lote usa [reconferência](note-revision.md) e `revise-notes`; não edite recibos antigos.
