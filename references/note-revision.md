# Reconferir nota sem reler a conversa intacta

Use quando uma nota já registrada precisar de correção autorizada após concluir os lotes. Preserve cópia recuperável da versão anterior antes de editar. A operação registra conferência declarada; não demonstra compreensão automática.

1. Confira a correção contra os trechos da fonte e as dependências relevantes. Registre motivo, localizador e dúvidas. Não altere a fonte nem recibos anteriores.
2. A conversa deve continuar idêntica e com cobertura técnica integral. Se mudou, siga o ciclo de acréscimos ou replanejamento; não use esta operação para ignorar mensagens novas.
3. Prepare um JSON novo `fde-conversation-notes-review-1` em destino autorizado: `source_id`, `source_sha256`, `state_sha256` do checkpoint antes da operação, `reviewer`, `reason`, `uncertainties` como lista e `notes` como lista.
4. Cada nota afetada traz `path` absoluto já registrado, `previous_sha256` da versão no checkpoint, `sha256` atual, `locator` da fonte conferida e `reason` da alteração. Inclua todas as notas alteradas; notas não afetadas continuam com seus hashes anteriores.
5. Execute com o Python e caminhos reais:

```sh
python FDE/scripts/conversation_review.py revise-notes CHAT.txt --source-id chat-123 --state ESTADO.json --receipt RECONFERENCIA.json
python FDE/scripts/conversation_review.py finish CHAT.txt --source-id chat-123 --state ESTADO.json
```

A operação mantém cursor, lotes e recibos anteriores; acrescenta um registro ligado à nova versão da nota. Recusa fonte alterada ou incompleta, estado desatualizado, nota alheia, hashes divergentes, nota alterada sem conferência e registro adulterado. A confirmação posterior inclui dúvidas do registro, sem promover análise semântica por hash.

Reconferir não cria nem edita as notas automaticamente, não resolve suas dúvidas e não autoriza escrita adicional. Sem acesso à fonte ou conferência possível, mantenha a correção pendente. Uma alteração de sentido exige verificar toda a evidência afetada, não apenas o parágrafo modificado.
