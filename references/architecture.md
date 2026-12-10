# Arquitetura FDE

## Núcleo e tradução

O sistema tem três camadas:

1. **Conhecimento canônico:** originais, notas-fonte e notas conceituais no Vault.
2. **Camada de tradução:** perfil, mapa do Vault, mapa de skills, convenções e permissões.
3. **Agente transitório:** Codex, Claude, Gemini ou modelo local. O modelo pode mudar sem migrar o conhecimento.

O alcance inclui as fontes autorizadas que forem úteis ao objetivo: computador, Drive, chats e, futuramente, outros canais. Integração ou acesso a um canal nunca é presumido. A FDE trata cada fonte pelo mesmo contrato de origem, localizador, data, cobertura, permissão e limites; um chat não define a arquitetura inteira.

Pastas ajudam a selecionar o contexto. Permissões do sistema ou do agente definem o acesso real. Links expressam relações úteis; links simbólicos apenas apontam para originais e podem atravessar a pasta compartilhada. Metadados tornam notas consultáveis.

Os três arquivos de tradução são o modelo apresentado por Nick Milo no [vídeo com Tiago Forte](https://www.youtube.com/watch?v=PwUGO74DYJQ): perfil, mapa do Vault e mapa de skills. Os cartões por original e o uso de symlinks são adaptações FDE propostas por Pedro, não prescrições do vídeo.

PARA organiza o conhecimento gerado no Mapa. Originais podem ficar fora do PARA; sua organização exige escopo próprio. [Contexto modular](context-memory.md) liga conversas, memória local e aprendizado, sem exigir árvores idênticas. O Vault pequeno pode ser duplicado antes de dar acesso de escrita à IA. A cópia protege os Markdown, mas um symlink continua apontando para o mesmo original externo.

Teste separadamente: ler Markdown, seguir o atalho e editar o destino. Com escrita concedida, a IA pode editar os Markdown do Vault; para alterar um original, explique a mudança e obtenha autorização explícita. No modo somente leitura, respeite as permissões reais do ambiente.

## Contexto, memória e aprendizado

- **Sessão:** estado temporário da conversa ou execução.
- **Atual:** prioridades, decisões vigentes, pendências e próximo passo.
- **Durável:** preferências, fatos estáveis e decisões com fonte.
- **Episódica:** falhas e correções úteis, com data e estado.
- **Conhecimento:** documentos, livros, vídeos e notas derivadas com localizadores.

O `memory.md` é porta de entrada, não depósito universal. Ele resume o agora e aponta aos módulos necessários.

Uma conversa preservada é evidência histórica, não a opinião vigente do usuário. Seu cartão pode ligar vários projetos e áreas. Extraia decisões, dores relatadas, correções, lacunas e riscos com referência à fala original; atualize as notas das entidades afetadas sem reescrever a fonte. Uma posição posterior pode superar a anterior, mantendo data e proveniência. Não transforme comentário isolado em preferência ou diagnóstico.

Para exportações textuais em atualização, siga [leitura incremental](incremental.md): `source_delta.py` confere o prefixo, entrega o acréscimo em lotes e salva o progresso somente após confirmação explícita. O agente ainda interpreta e verifica notas; o script não extrai decisões. Prefixo alterado exige reanálise das notas dependentes.

O contexto da tarefa é montado temporariamente desses registros. O aprendizado é a regra reutilizável derivada de experiência ou preferência confirmada, com alcance explícito. Consulte [memória](memory.md) para escrita e retomada.

## Ciclo de engenharia

1. Definir resultado e critério de aceitação.
2. Recuperar o menor contexto suficiente.
3. Executar dentro do alcance autorizado.
4. Verificar estrutura, evidência e comportamento.
5. Registrar somente o aprendizado reutilizável.

Falhas reais viram casos de teste antes de novas regras gerais. Uma correção textual isolada não comprova melhoria do sistema.
