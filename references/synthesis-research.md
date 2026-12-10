# Pesquisa para síntese fiel

Consulta: 30/09/2026. Fontes primárias, sem promessa de melhor prompt universal. Recomendações abaixo são adaptações à FDE; resultados publicados não medem nosso Vault ou o modelo atual.

## Técnicas incorporadas

1. Instruções específicas, contexto delimitado e exemplos consistentes. O [guia do Gemini](https://ai.google.dev/gemini-api/docs/prompting-strategies) trata prompting como processo iterativo. Aplicação: objetivo, fontes, cobertura, saída esperada e exemplos de preservação de exceções. Formato válido não comprova verdade.

2. Evidência antes da resposta. O [experimento da Anthropic](https://www.anthropic.com/news/prompting-long-context), de 2023, avaliou extração de trechos e exemplos em perguntas sobre documentos longos. Aplicação: selecionar evidências localizadas antes de sintetizar. Não extrapolar aqueles resultados para qualquer modelo nem exigir exposição de raciocínio privado.

3. Contexto preservado por unidade. [Lost in the Middle](https://arxiv.org/abs/2307.03172) observou sensibilidade à posição da informação nos modelos e tarefas estudados. [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval) situa trechos para recuperação. Aplicação: carregar sujeito, período, cabeçalho e relações entre partes; revisar decisões intermediárias. Isso não exige instalar embeddings nem comprova que lotes sejam sempre superiores ao contexto inteiro.

4. Conferência por afirmação. [FActScore](https://arxiv.org/abs/2305.14251) decompõe texto em fatos e mede apoio em fontes. Aplicação: verificar cada afirmação material com localizador. Sua precisão factual não mede sozinha omissões ou utilidade; acrescentamos a conferência inversa, da fonte para a nota. Esse complemento é decisão de projeto da FDE.

5. Verificação ancorada. [Chain-of-Verification](https://arxiv.org/abs/2309.11495) separa rascunho, perguntas de verificação e revisão, com resultados em tarefas específicas. Aplicação: responder perguntas de checagem pela fonte sem tomar o rascunho como prova. Verificação pelo mesmo modelo continua sujeita a erro correlacionado.

## Técnicas que não adotamos como receita

[Chain of Density](https://arxiv.org/abs/2309.04269) estudou resumos progressivamente mais densos com tamanho fixo, incluindo preferência humana em notícias. Aproveitamos a busca por informação relevante omitida, mas não impomos densidade ou comprimento fixos: podem prejudicar legibilidade e apagar condições. Modularizar é preferível a cortar ressalvas.

[Limites da autocorreção](https://arxiv.org/abs/2310.01798), estudo de raciocínio de 2023/2024, encontrou falhas e degradações sem feedback externo. Não prova incapacidade de todos os modelos atuais; sustenta evitar “revise melhor” como único controle. Usar fonte, cálculo e casos conhecidos.

Persona de especialista, prompt longo, múltiplos agentes ou consenso não garantem fidelidade. Não há base nesta pesquisa para anunciar percentual de ganho na FDE. Controle de versão e comparação de resultados são necessários.

## Como demonstrar ganho

Conservar fontes e condições, comparar o procedimento anterior com o revisado. Revisar suporte factual, preservação de decisões/condições, conflitos, cobertura e recuperabilidade; separar tempo/custo de qualidade. Incluir material com resposta ausente, versão superada e evidência no meio do texto. Casos sintéticos são sementes; os casos reais precisam de gabarito conferido e avaliação independente quando disponível. Nenhuma execução de modelos foi realizada nesta pesquisa.
