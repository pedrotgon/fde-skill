# Pastas técnicas: inventário e leitura por função

## Regra adotada

Não excluir toda pasta de projeto como técnica. Código original, documentação, rascunhos e recuperação de trabalho continuam no alcance da análise. Dependências reinstaláveis e saídas de compilação comprovadamente recriáveis entram no inventário, com exclusão de leitura explícita. Nome de pasta não comprova a função: dependências podem conter alterações locais, e uma saída gerada pode ser a única cópia disponível.

Caches com conteúdo pessoal ou recuperação exigem análise. Função desconhecida mantém pendência e leitura prevista; não exclua por suposição. Não apagar nem executar arquivos para testar se são importantes. Esta política não concede acesso a credenciais ou contas.

## Coordenador

acervo.py discover agora percorre pastas técnicas acessíveis no alcance autorizado e registra metadados. Nomes conhecidos apenas marcam technical_candidate; a marca não exclui leitura. Symlinks, credenciais e arquivos especiais continuam excluídos com motivo.

```sh
python acervo.py classify --state /saida/acervo.json /raiz/node_modules --kind recreatable --reason "Dependências reinstaláveis verificadas, sem alterações locais necessárias" --confirm-recreatable
python acervo.py classify --state /saida/acervo.json /raiz/cache-editor --kind personal --reason "Recuperação de trabalho local identificada"
```

Confirmar exige evidência da origem, capacidade de reconstrução e ausência de conteúdo único necessário. Se isso não puder ser demonstrado, use uncertain. A declaração do operador não prova reconstrução automaticamente. O script nunca deduz recriabilidade só pelo caminho.

A classificação abrange apenas arquivos já inventariados e a versão conferida. Arquivo novo ou versão alterada volta à leitura pendente. report mostra read_exclusions sem marcar como analisado; analysis_complete permanece falso enquanto existir arquivo não analisado. Exclusão intencional de leitura não é falha de descoberta nem análise concluída.

read recusa fonte excluída até reclassificação. Check do Inbox continua exigindo análise integral e notas; classificar como recriável não libera movimentação. inventory.py mantém sua função auxiliar de inspeção e filtros antigos; não substitui o coordenador no levantamento abrangente.

## Projeto de código

Reutilize uma nota Tudo sobre: nome do projeto como entrada para arquitetura, execução/testes, estado verificado, decisões, arquivos relevantes e pendências. README, PRD e AGENTS.md ajudam, mas não substituem conferência da implementação. Nota não deve copiar todo código. Módulos adicionais precisam de utilidade concreta e relações explícitas.

A nota-resumo do inventário é produzida pelo agente a partir do relatório, com raízes, cobertura, exclusões e pendências. Não foi implementada geração automática de síntese sem conferência.
