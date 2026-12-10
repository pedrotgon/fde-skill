# Vídeo: imagem, fala e som na mesma linha do tempo

Use ao analisar vídeo. A abordagem combina registro de montagem com evidência multimodal; é uma convenção FDE, não um padrão universal de Hollywood. A pergunta é: o que acontece, o que se ouve e como um modifica o sentido do outro?

## Relógio e origem

Identifique arquivo, versão, duração e origem dos tempos. Trabalhe com segundos no vídeo original. Preserve timestamps do contêiner; não calcule tempo apenas pelo número do quadro em vídeo com taxa variável. Áudio extraído e recortes devem registrar seu deslocamento em relação ao original. Verifique início, meio e fim para detectar atraso ou desvio crescente. Se não puder comprovar sincronismo, declare incerteza temporal.

Bruto, editado e final são fontes distintas. Nunca aplique os tempos de uma versão à outra sem mapa de correspondência comprovado.

## Aquisição econômica, aprofundamento localizado

1. Reuse a transcrição integral com tempos. Mantenha sons relevantes, música, silêncio e voz fora de quadro separados da fala literal.
2. Identifique cortes, troca de slide/tela e eventos dentro de planos longos. Corte visual não é necessariamente mudança de assunto; fala pode atravessar cortes.
3. Inspecione imagem junto do áudio no mesmo intervalo. Começo, meio e fim de cenas servem para triagem; movimentos, demonstrações e eventos breves exigem sequência contínua ou amostragem mais densa. Um quadro isolado não comprova ação.
4. Aumente detalhe onde houver texto importante, referência como “isto aqui”, mudança visual, dúvida ou conflito. OCR auxilia, mas leitura deve ser confirmada na imagem.
5. Conserve intervalos observados, método e lacunas. Amostras esparsas nunca equivalem a assistir tudo. Conteúdo sem fala também exige análise visual.

O leitor atual em `scripts/readers/media.py` limita a extração a 12 quadros e usa passo padrão de 30 segundos. É triagem, não execução deste protocolo. Sem ferramenta para aprofundar, registre análise audiovisual parcial; não fabrique observações nem marque cobertura integral.

## Registro por intervalo

Produza `Alinhamento audiovisual.json` e sua versão legível em Markdown, dividida até 4.400 caracteres. Cada registro contém:

- ID, início/fim e versão da fonte.
- Fala literal ou links para segmentos da transcrição.
- Imagem observada: ações, elementos, texto visível e quadro/recorte de evidência.
- Som não verbal observado, ou “não conferido”.
- Relação: confirma, complementa, contrasta, independente ou indeterminada.
- Interpretação separada, com justificativa e limites.
- Cobertura efetiva, dúvidas e próxima conferência necessária.

Associe segmentos por sobreposição de intervalos. Se uma fala cruza cenas, vincule o segmento às cenas afetadas; não invente precisão por palavra para tempos de blocos de 30 segundos. Proximidade temporal não comprova que uma pessoa visível é quem fala. Mantenha autoria desconhecida quando necessário.

Narração sobre outra imagem, voz fora de quadro, música irônica e áudio que antecipa um corte podem ser intencionais. Registre o contraste; não o corrija como erro de sincronismo. Intenção do autor é hipótese salvo evidência.

## Entrega e pendências

A nota principal liga original, TXT integral, partes Markdown, JSON técnico e alinhamento audiovisual. Resuma o que foi dito, o que só a imagem revelou e onde houve divergência. Não misture descrições visuais à transcrição literal. Exemplo fictício: fala “a receita cresceu”, gráfico cai; registrar contraste e conferir eixos/período antes de concluir erro.

No Q&A, explique achado e evidências antes da pergunta. Peça ajuda humana apenas sobre ambiguidade específica que permaneça após conferência automática. Falta de ferramenta é limitação técnica, não obrigação de o usuário revisar tudo. Não declare conclusão integral com lacunas materiais.

## Base consultada

Pesquisa do IDE: sessão 83997baf-d636-4b92-9a4f-4e6fd7186d47, passos 189 a 193. Conferência e limites: [fontes](audiovisual-sources.md). Não enviar vídeos a serviços externos nem instalar modelos por esta regra; acesso e custos exigem alcance autorizado.
