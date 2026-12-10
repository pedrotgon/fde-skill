# Recuperação progressiva

## Padrão inicial

Notas Markdown orientam a recuperação; originais acessíveis permitem verificar as afirmações. A recuperação segue:

1. abrir o índice pertinente;
2. buscar por nome, caminho, metadado e texto;
3. ler os cartões ou notas-fonte mais promissores;
4. seguir o link para o original quando a pergunta exigir detalhe, atualidade ou confirmação e houver acesso;
5. refinar a consulta, comparar evidências e responder com localizador.

Se o original estiver inacessível, responda apenas até o nível comprovado pelo Markdown e declare essa limitação. Um cartão resumido não equivale à leitura integral da fonte. Para imagens e vídeos, descrição, transcrição, OCR e tempo de cena indicam método e pendências. Áudio segue [transcrição e revisão](audio-transcription.md); nota pendente não comprova a fala.

Conversas já analisadas seguem [ciclo obrigatório](conversation-lifecycle.md): consulte Markdown; reabra evidência apenas para reparar lacuna, conflito ou fonte alterada, com motivo. Defina limite de passos e parada. Semelhança não basta; evite busca indefinida por ganho marginal.

## Índice derivado

Um JSON pode acelerar descoberta e interoperabilidade. Deve conter caminho relativo, título, tipo, fonte, localizador, aliases, links e data de modificação. IDs usam caminho canônico, não apenas o nome do arquivo. O índice nunca substitui o Markdown e pode ser recriado.

O indexador preserva wikilinks e links Markdown inline comuns, origem, relações, maturidade e `updated`. Não resolve todos os dialetos nem valida destinos. Metadados usam [PyYAML com SafeLoader](https://pyyaml.org/wiki/PyYAMLDocumentation), inclusive listas inline e datas; formato inválido, chave duplicada ou relações sem lista são erros. Instale o perfil `vault` somente se necessário e autorizado.

Busca textual e índice recusam raiz ausente, erro de travessia e UTF-8 inválido; erro não vira ausência de conteúdo. Não seguem symlinks filhos. O índice exige JSON e `--replace` para um índice FDE existente; não sobrescreve notas ou JSON de outro tipo. Publicação é atômica, sem transação entre notas e índice. A busca é lexical, não semântica; o agente refina consultas quando necessário.

## Quando adicionar banco

Adote SQLite com busca textual quando o volume ou a latência prejudicar casos reais. Adicione busca semântica somente se perguntas conceituais falharem na busca textual. Busca híbrida combina texto, semântica, metadados e reordenação quando houver ganho medido.

Não implemente RAG por moda. Antes, compare alternativas com o mesmo conjunto de casos. Separe avaliação da recuperação e da resposta final.

## Portabilidade

Exponha a busca por uma interface estável, como script ou MCP, somente depois que o contrato de entrada, saída, fontes e erros estiver validado. Assim, diferentes modelos usam o mesmo núcleo sem copiar o Vault.
