# Leitura incremental com checkpoint

Conversas seguem [ciclo obrigatório](conversation-lifecycle.md) e [blocos auditáveis](conversation-review.md) na integral inicial e nos acréscimos. Use o commit estrito de conversa; o genérico abaixo não comprova sua conferência.

Use para conversas exportadas, logs ou outras fontes textuais UTF-8/UTF-8 com BOM que recebem acréscimos. Isso não conecta aplicativos, não interpreta mensagens automaticamente nem lê PDF/Office incrementalmente. Para esses formatos use os cursores de [leitores](document-readers.md).

## Fluxo do agente

1. Identifique fonte e ID estável no cartão/mapa existente. Escolha checkpoint JSON técnico separado do original e um destino autorizado para o plano. Não grave esses arquivos em modo análise.
2. Execute `plan` para verificar o prefixo já processado e obter somente o lote novo, com contexto anterior identificado. Planejar não salva estado nem avança a análise.
3. Leia todas as seções novas. Para conversas, reuse Markdown como contexto anterior, sem reanalisar o prefixo. Extraia fatos, decisões, correções, dores, hipóteses, riscos e dúvidas com localizador. Sugestões da IA não são escolhas humanas.
4. Atualize e confira as notas autorizadas, preservando o histórico e o estado vigente. Registre lote/`plan_id` junto às fontes que ele sustentou. Se não houver escrita autorizada, entregue a análise no chat e não confirme persistência para outro agente.
5. Salve o plano em JSON separado da fonte e execute `commit` apenas após o lote estar processado e a persistência pertinente verificada. Se `has_more` for verdadeiro, repita `plan` para o próximo lote. Falha ou interrupção antes do commit deixa o lote pendente.

Nos exemplos, substitua `python`, `FDE`, caminhos e ID pelos valores reais. Salvar o plano via redirecionamento exige destino novo autorizado; não sobrescreva uma saída anterior por hábito.

```sh
python "FDE/scripts/source_delta.py" plan "CHAT.md" --source-id "chat-123" --state "ESTADO.json" --max-units 100
python "FDE/scripts/source_delta.py" commit "PLANO.json" --state "ESTADO.json" --confirm-processed
```

## Fonte alterada e repetição

O checkpoint registra bytes processados e SHA-256 do prefixo, sem guardar a transcrição. Uma atualização apenas por acréscimo reutiliza o prefixo. Mudança ou redução de trecho já processado produz `status=changed`, código 2 e nenhum checkpoint novo. Reveja as notas dependentes; depois use `plan --restart` para reanálise do texto desde o início. O script não identifica qual conclusão semântica mudou.

Mudança na fonte depois do plano, outro ID no estado ou alteração do checkpoint bloqueiam commit. Uma resposta interrompida não avança o cursor. Repetir o mesmo commit é recusado, impedindo marcar o lote duas vezes. Notas parcialmente escritas antes de falhar precisam ser conferidas pelo agente antes da retomada; não há transação conjunta entre notas e checkpoint.

O ID identifica a mesma fonte mesmo se a exportação mudar de caminho. Atualize links pertinentes. Não reaproveite checkpoint para outra conversa. Linhas longas são divididas sem partir UTF-8; reúna fragmentos antes de interpretar. Contexto anterior limita-se a 2.000 caracteres; em conversas, consulte os Markdown.

## O que é comprovado

O script detecta mudança de prefixo, delimita lotes e grava progresso explicitamente confirmado. UTF-8 inválido, fonte acima do limite e links simbólicos são recusados. Limite de entrada padrão: 50 MB; os bytes são carregados para comparação, enquanto a evidência enviada ao agente é limitada por lote.

Hash verifica bytes, não compreensão. `commit` confia na declaração do operador; não verifica se as notas estão completas. Cursor de leitura não é índice de mensagens, diagnóstico, autorização nem aprovação de implantação. O script não reescreve originais nem resolve colisões nas notas. A escrita JSON usa publicação atômica; escritores concorrentes ainda exigem coordenação do agente.
