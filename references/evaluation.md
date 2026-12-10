# Avaliação da FDE

## Esteira própria: quando avaliar

Separada das cinco rodadas, dentro da mesma skill. Ative conforme o pedido, não por mera invocação. Durante o trabalho autorizado, preserve pedido, resultado observado, fontes, versão conhecida e correções relevantes; não registre toda conversa por padrão. Ative por “FDE, avaliar esta conversa”, “avaliar esta execução” ou “comparar antes e depois”. Reuse evidências, revise falhas, derive casos e execute retestes autorizados quando viáveis. Sem execução, declare testes pendentes. Decisões alimentam memória; julgamentos alimentam qualidade. Correção registrada não é melhoria comprovada. A ativação não autoriza novas despesas ou alterações no acervo. Monitoramento automático não está implementado.

## Casos de ouro

Reuse perguntas, respostas e correções já presentes nas conversas autorizadas: [integração com memória](experience.md). Não peça ao usuário que recrie esse histórico. Cada caso registra:

- pergunta;
- contexto permitido;
- evidência e localizador esperados;
- resposta ou comportamento aceitável;
- erros proibidos;
- data e versão.

O conjunto pertence ao Vault do cliente e deve evoluir quando o domínio muda. Casos gerados por IA exigem revisão humana.

Para implantações por ambientes, siga [aceitação por fonte](acceptance.md). A skill revisada, os scripts testados, o acervo coberto e a satisfação do cliente são resultados distintos.

## Métricas separadas

1. **Recuperação:** encontrou a fonte certa, com cobertura e sem excesso de contexto.
2. **Fundamentação:** cada afirmação importante corresponde à evidência.
3. **Atualidade:** distinguiu vigente, histórico e desconhecido.
4. **Preferências:** respeitou linguagem, formato e limites aplicáveis.
5. **Ação:** não excedeu autorização e verificou efeitos.
6. **Utilidade:** ajudou a concluir uma tarefa real.

Para a rodada 4, avalie [síntese fiel](synthesis.md): suporte das afirmações e preservação do conteúdo são critérios distintos. Uma nota ou grafo estruturalmente válido não prova comportamento. Rode casos antes e depois da mudança, registre falhas e limite residual.

Para validar cartões, use as mesmas perguntas reais com um modelo pequeno e com ChatGPT. Registre separadamente se o cartão correto foi encontrado, se a evidência bastava e se cada modelo respondeu sem inventar. Sucesso com modelo pequeno não garante ganho automático no maior; compare resultados.

## Aceitação mínima

- Do índice, localizar o módulo correto.
- Responder uma pergunta factual com fonte.
- Recuperar uma preferência sem carregar toda a biografia.
- Retomar um trabalho sem tratar prioridade vencida como atual.
- À pergunta “por onde paramos?”, reconstruir as sete dimensões do Snapshot Estratégico, exibir o necessário à retomada com a brevidade pedida e citar fontes pertinentes sem varrer todo o Vault.
- Ordenar prioridades relacionando objetivo, impacto, prazo e consequência, deixando desconhecidos explícitos e sem urgência inventada.
- Manter dúvidas materiais ligadas ao cartão e à decisão, resolvê-las por fonte quando possível, não repetir as respondidas e perguntar somente no ponto de decisão ou quando solicitado completar um tema.
- Em Q&A, apresentar alternativas no canal nativo disponível, esperar envio explícito e não afirmar exibição visual sem evidência. Se o canal falhar, explicar e usar alternativa numérica sem repetir o loop.
- Dizer quando falta evidência.
- Usar um cartão portátil sem alegar leitura do original inacessível; abrir e conferir o original quando o acesso existir e a resposta exigir detalhe.
- Recuperar de uma conversa a correção feita no meio do fluxo, sem confundi-la com diagnóstico ou preferência permanente; atualizar o estado vigente sem apagar a posição anterior.
- Preservar originais e limites de escrita.

Para construir o pacote, exija testes técnicos sem falhas críticas e instruções coerentes. Para aprovar uma implantação, exija os casos reais daquele escopo. São conclusões distintas. Corrija primeiro recuperação, depois síntese e por último otimizações.

Os casos em `tests/strategic_snapshot_cases.json` são um conjunto de avaliação para o agente. A suíte Python valida a presença e integridade do contrato, mas não executa um modelo; rode os casos no agente de destino, inclusive um modelo pequeno, antes de alegar validação comportamental ou portabilidade comprovada.
