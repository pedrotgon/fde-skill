# Primeiro teste da FDE

## O que você recebe

Uma pasta de skill com instruções e scripts, não um aplicativo. Ela orienta a IA por modos selecionados conforme a tarefa: entender, mapear, transformar, recuperar e evoluir. O perfil é construído no ambiente do cliente; o pacote não contém dados pessoais.

## Instalação

Envie o ZIP ao agente com acesso a arquivos e terminal. Peça para extrair e instalar apenas a pasta fde, seguindo [instalação](install.md). Se houver versão anterior, preserve-a antes de substituir. Confira que o agente encontrou SKILL.md. Não basta anexar o ZIP a um chat sem execução local.

Peça o diagnóstico de scripts/doctor.py. Para PDF e XLSX, autorize, se necessário, scripts/setup.py documents em ambiente Python isolado. O agente deve mostrar onde será instalado e usar esse Python nas leituras. A skill não instala Python por conta própria. Drive e Notion exigem conexão separada.

## Primeiro comando

Em uma conversa nova, `/fde` abre o índice e o estado atual quando acessíveis. A IA pergunta apenas sobre lacunas que mudem o resultado; não reinicia entrevistas nem varre a raiz automaticamente. Para uma análise delimitada, informe o objetivo e a fonte.

## Mensagem para análise específica

> Use a FDE. Quero testar com uma pasta pequena que vou indicar. Primeiro confirme o acesso e as ferramentas disponíveis. Reaproveite o contexto que já tem sobre mim; pergunte apenas o que faltar para entender meu objetivo pessoal ou empresarial. Liste e analise os arquivos em modo somente leitura. Não crie notas nem mova arquivos agora. Explique o que encontrou, cite arquivo e página/aba/linha, mostre o que faltou ler e recomende o próximo passo. Não amplie o acesso para outras pastas.

Escolha de 5 a 10 arquivos conhecidos, preferindo TXT, DOCX, PDF com texto e XLSX. Informe o caminho ou selecione a pasta no ambiente. Evite começar pelo computador inteiro.

## Como conferir

1. Compare com um fato conhecido em cada formato: parágrafo, página, célula e fórmula.
2. Peça ao agente para terminar os lotes pendentes. Limite atingido não é leitura completa.
3. Confira uma conclusão contra a fonte. Fórmula e valor em cache são diferentes; gráficos e imagens podem continuar pendentes.
4. Só depois autorize notas ou organização, com destinos claros e cópia prévia se desejada.

## O que pode ser entregue

Na análise: explicação no chat com fontes e lacunas. Quando solicitado: perfil modular, notas Markdown, inventário/evidências JSON e proposta de organização. PDF final ou PRD não são saídas obrigatórias. Para projeto de código, uma nota por projeto, não uma nota por arquivo JavaScript.

## Retorno do piloto

Informe ambiente/agente, formato, resultado esperado e resultado observado. Envie um exemplo fictício que reproduza a falha, quando possível; não compartilhe documentos confidenciais ou credenciais. Diga também se a explicação ficou clara e se houve ação além do autorizado.

O pacote foi testado localmente; Windows e a execução completa por cada agente precisam de piloto. Testes de scripts não comprovam o comportamento da IA nem a exatidão de toda síntese.
