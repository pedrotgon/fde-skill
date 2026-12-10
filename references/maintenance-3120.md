# Manutenção FDE 3.1.20

Data: 09/10/2026. Alcance: instruções, coerência das referências, casos de avaliação e pacote técnico. Cópia recuperável da instalação anterior preservada fora da descoberta de skills.

## Falhas corrigidas

1. A abertura exigia quatro opções, enquanto o protocolo proibia opções artificiais. Agora a quantidade depende da decisão e da ferramenta.
2. A entrada mandava perguntar depois de responder. Agora só há pergunta se faltar uma decisão material ou houver diálogo guiado solicitado.
3. Regras de resposta e estado se repetiam nos três módulos de Q&A. Estado fica em qa-continuous, conteúdo em qa-protocol e ferramenta em question-cards.
4. O card podia impedir a resposta quando o executor só aceitava esclarecimentos. Agora essa limitação exige resposta no canal permitido, sem criar escolha artificial.
5. Texto comum era rejeitado como submissão, sem distinguir autorização explícita no chat. Agora a decisão pode ser reconhecida no canal real.
6. A organização ainda recomendava 5 Vault. Agora usa o Mapa existente e não cria árvore duplicada.
7. A política afirmava que só setup acessava rede. A preparação de modelos também pode acessar rede com autorização.
8. Faltava contrato concreto de escrita. communication.md liga resposta ao pedido, evidência, limite e ASD-STE100. ste-source.md distingue regras inglesas das adaptações.
9. O guia de construção repetia toda a suíte antes do próprio construtor. Agora o construtor é a verificação final do pacote.

## Preservado

Cinco rodadas, consulta de contexto, critérios de classificação, autorização, leitura por lotes, transcrição completa e modular, conferência audiovisual, proteção dos originais e limites de dados sensíveis. Nenhum original do acervo foi alterado nesta manutenção.

## Verificação

O resultado técnico desta construção fica em RELEASE.json: testes executados, falhas, pulados, ambiente, arquivos e hashes. Casos de Q&A foram atualizados e ampliados. São cenários para avaliação do agente, não prova de comportamento.

A inspeção das instruções e as verificações técnicas não equivalem a auditoria de segurança exaustiva do código. Não houve execução independente dos cenários em Codex, Antigravity ou Windows. Não há prova de recarga em conversas abertas. Não foi alterada configuração global de modelo ou verbosidade.

A instalação canônica é compartilhada pelo alias local de skills quando ele aponta para a mesma pasta. Cópias antigas e ZIPs já enviados não se atualizam automaticamente. O novo pacote deve ser identificado pela versão e pelo manifesto.
