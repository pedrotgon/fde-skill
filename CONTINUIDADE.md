# FDE 3.1.25: estado da manutenção

Mudança de 23/11/2026: modo prova (Q&A contínuo) é o padrão e só desliga por pedido explícito; rodar a FDE executa as cinco rodadas em sequência; cada rodada grava a saída em Markdown modular no Mapa vigente e termina numa parada para dúvidas antes da próxima. Comportamento de agente real ainda não observado.

Revisão unificada em 22/10/2026. Integra a revisão visual, mitigação de revisão de áudio, identidade documental e o protocolo de autorização de fontes acima do teto de 200 MB.

## Regras vigentes

- [Comunicação](references/communication.md): resposta concreta, resultado observado, fonte e limite. ASD-STE100 é a referência de escrita, com adaptação explícita ao português.
- [Q&A contínuo](references/qa-continuous.md): estado e espera. Não exige pergunta em toda resposta.
- [Protocolo](references/qa-protocol.md): responder à dúvida antes de pedir uma decisão. Other é interpretado pelo conteúdo.
- [Interfaces](references/question-cards.md): recursos e limitações do executor. Restrição de card não permite omitir a resposta.
- [PARA](references/para.md): contexto atual antes de classificar. Pasta e memória antiga não provam vínculo atual.

A abertura deixou de exigir quatro opções. A rodada de organização usa Mapa e preserva nomes existentes. Os critérios de leitura, transcrição integral, revisão de trechos incertos, proteção de originais e dados sensíveis continuam em suas referências.

## Evidência e limites

[Registro da manutenção](references/maintenance-3120.md) lista alterações e verificações. O manifesto RELEASE.json identifica o pacote e os testes daquela construção. Uma instalação alterada depois dele exige nova conferência.

Testes de scripts não comprovam clareza, obediência ou exibição de cards. Uma sessão já aberta pode manter regras antigas. A confirmação de recarga exige observar a leitura da versão atual no executor, sem confundir isso com avaliação do comportamento.

Nenhum acervo é reorganizado pela manutenção da skill. Nenhuma conversa de outro agente é controlada sem autorização para essa ação.

## Mitigação de revisão de áudio

[evidência de revisão](references/audio-review-evidence.md) distingue ausência de texto e silêncio, exige proveniência localizada e coerência entre notas e JSON vigente. Atualização de instruções, sem mudança nos scripts ou homologação comportamental. A recarga por agentes abertos precisa de leitura observada. ZIPs anteriores permanecem com seu conteúdo original.

## Identidade documental

[Identidade e campos](references/identity-fields.md) exige sujeito, valor literal e fonte lida antes do preenchimento; compara cada formato entregue e contém derivados com nome errado. Mudança de instruções, sem garantia de obediência ou regeneração de documentos.

## Autorização de arquivos grandes e contratos visuais

[Inbox e acervo](references/acervo-pipeline.md) e scripts atualizados incorporam:
1. `visual_contract.py` e validação visual de vídeo sem áudio via recibo e conferência de quadros sem recompressão.
2. `acervo.py authorize` permitindo autorização explícita e controlada para arquivos acima do teto padrão de 200 MB com hash, versão e limite customizado.
