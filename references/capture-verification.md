# Conferência de captura e memória

## Aprovação e evidência são independentes

Uma resposta no card autoriza a ação escolhida no alcance declarado. Não atesta a fidelidade da nota, a leitura integral do histórico, a execução de uma proposta ou a vigência de todas as decisões. Nem silêncio nem pré-seleção aprovam.

Aplique este contrato ao capturar conversas, consolidar memória ou reparar notas existentes. Distribua o conhecimento conforme [contexto modular](context-memory.md), sem concentrar todos os assuntos no cartão da conversa. Use [síntese fiel](synthesis.md) para conferir nos dois sentidos. Não exponha raciocínio privado; registre fontes, ações observáveis e resultados.

## Registro mínimo proporcional

Na nota-fonte, identifique provedor, conversa, caminho/ID, versão ou data observada, intervalos realmente lidos e partes pendentes. Ler arquivos por script para buscar palavras não equivale a examinar seu conteúdo. Um resumo anterior é outra fonte; não herda a cobertura do original.

Para cada afirmação material, registre no corpo ou módulo pertinente:

- Conteúdo e natureza: escolha humana, declaração de outra IA, fato conferido, inferência ou desconhecido.
- Fonte e localizador específico: mensagem/etapa, linha, página ou intervalo. Abra o trecho, não apenas o arquivo citado.
- Data, pessoa/projeto e alcance; condição e exceção quando houver.
- Evidência da conferência e conflito, revogação ou pendência relevante.

Uma frase pode exigir fontes distintas. A seleção de um card que manda capturar uma conversa não confirma todas as propostas nela contidas. Uma alegação de execução exige resultado observável ou registro da ação; confirmação estrutural de JSON não comprova verdade.

## Estados e promoção

Mantenha separadas cobertura e verificação:

- `capture_authorized`: registra a autorização e seu alcance.
- `coverage_status`: `partial`, `complete` ou `unknown`, sempre com intervalos/localizadores.
- `analysis_status`: `indexed`, `described`, `understood` ou `validated`, conforme naming-notes.md.

`validated` exige conferência das afirmações materiais contra suas fontes e da cobertura relevante no sentido fonte para nota. Uma nota parcial pode validar apenas trechos explicitamente delimitados; nunca valida a conversa inteira. Partes incertas ficam identificadas, sem promoção por inércia.

Antes de reutilizar memória como decisão vigente, compare fonte, alcance e instruções atuais. Data mais recente isolada não revoga uma regra. Pausa de um episódio não vira confirmação obrigatória universal. Nenhuma nota de memória enfraquece uma restrição atual de acesso ou escrita.

Siga o [ciclo obrigatório](conversation-lifecycle.md) e a [trava de cobertura](conversation-review.md) na integral inicial e nos acréscimos. A conclusão exige intervalos, conferência entre lotes e fidelidade das notas; recibo isolado não basta.

## Reparar e encerrar

Preserve cópia recuperável. Marque conteúdo sem comprovação como `needs-review`; conserve a origem e o estado anterior. Corrija módulos derivados somente com evidência, sinalizando o que foi superado. Avance checkpoint apenas sobre intervalos efetivamente processados e notas salvas conferidas; um checkpoint não valida os demais trechos.

Relate separadamente notas criadas/alteradas, cobertura, conflitos e pendências. Nos testes, discrimine executados aprovados, falhas e pulados. Sem avaliação do agente, não declare melhoria de comportamento. Pare a revisão do escopo quando a conferência estiver concluída ou a lacuna estiver explicitamente registrada.

Cards exigem [conferência própria](conversation-cards.md): pergunta, todas as opções, resposta enviada, vínculo e alcance. Contabilize cards, respostas associadas e pendências; respostas em ferramentas também são conteúdo público.

Anexos de áudio e fala em vídeo exigem [transcrição integral e conferência da gravação](audio-transcription.md). Texto automático, metadados ou transcrição antiga sem correspondência não validam conteúdo; preserve incertezas e bloqueie promoção.
