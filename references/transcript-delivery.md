# Transcrição integral e leitura modular

Aplica-se à entrega autorizada de transcrições de áudio e da fala em vídeos. O original é preservado. Esta regra orienta entregas futuras; não autoriza migrar o acervo por iniciativa própria.

## Um conteúdo, duas formas de leitura

Preserve sempre um arquivo único `Título - Transcrição integral.txt`, UTF-8, com toda a transcrição em ordem e os tempos. Não divida esse arquivo, não o resuma e não limite sua extensão a 4.400 caracteres. O limite é dos Markdown. O TXT é a versão legível completa; JSON técnico não o substitui.

Mantenha também a transcrição em Markdown para navegação. Se couber, use um arquivo. Se ultrapassar 4.400 caracteres, crie partes numeradas, cada uma dentro desse limite, contando metadados, títulos e links. Divida em limites de fala ou parágrafo quando possível, sem cortar conteúdo. Uma fala longa pode continuar na parte seguinte, com identificação de continuidade. Todas as partes juntas devem preservar o texto e a ordem do integral, sem omissões nem duplicação de falas.

Derive o TXT e os Markdown da mesma versão da transcrição. Preserve tempos e falantes quando identificados; não invente autoria. Marque trechos inaudíveis ou incertos e seus tempos. Diferencie cobertura integral de certeza sobre todas as palavras. Não use resumo, limpeza editorial ou reescrita como substituto da fala transcrita.

## Nota principal

Uma nota-fonte Markdown representa a gravação e funciona como entrada, sem exigir o nome `index.md`. Reuse uma nota equivalente existente. Ela contém identificação e duração conhecidas, visão geral, assuntos, decisões quando houver, dúvidas, estado da análise e links para:

- gravação original;
- TXT integral único;
- partes Markdown, na ordem;
- JSON técnico e revisão, quando existentes;
- módulos temáticos úteis.

Resumo, decisões e dúvidas são seções da nota principal, não arquivos obrigatórios. Extraia módulos por assunto apenas quando agregarem valor. Para vídeo, siga o [alinhamento audiovisual](audiovisual-alignment.md): relacione imagem, fala e som por intervalo, mantendo a transcrição literal separada.

## Exemplo de entrega longa

- `Reunião de planejamento.md`: nota principal.
- `Reunião de planejamento - Transcrição integral.txt`: conteúdo completo em um arquivo.
- `Reunião de planejamento - Transcrição 01.md` e seguintes: o mesmo conteúdo dividido para leitura.
- JSON de transcrição e recibo de revisão: evidência técnica preservada.

A duração não fixa o número de partes: use o tamanho real e os limites de sentido. As partes têm links para a nota principal e para anterior/próxima quando houver. A nota principal lista todas elas.

## Apresentação e consistência

Apresente a nota principal no Q&A conforme as capacidades do canal e ofereça acesso ao integral e às partes. Não despeje a transcrição completa no chat por padrão. Mostrar ou salvar não comprova leitura humana nem aprovação. Consulte detalhes sob demanda para evitar repetir conteúdo e consumir contexto sem necessidade.

Antes de declarar entrega completa, confira correspondência entre integral, partes, tempos e versão técnica. Não invente recibo automático: o leitor atual produz o JSON; TXT, Markdown e nota principal são entregas adicionais que o agente precisa gerar no destino autorizado. Se faltarem, declare a entrega pendente.

Correções preservam a versão anterior e atualizam integral e partes juntos. Não mantenha versões divergentes como se fossem atuais. Siga [revisão de áudio](audio-transcription.md) para fidelidade e dúvidas humanas.
