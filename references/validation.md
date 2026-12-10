# Histórico de validação técnica

Casos do agente: `tests/strategic_snapshot_cases.json`.

## Construção do pacote

Siga [construção](build.md) para testes e ZIP. O manifesto identifica conteúdo e resultado técnico, sem comprovar um agente. Dependências de testes não são obrigatórias no uso.

## Testes executados

Histórico inicial: 36 testes técnicos passaram em macOS/Python 3.12.14.

Sem bibliotecas: 30 passaram, 6 pulados. OCR testou comandos, não reconhecimento real. PDF/XLSX foram lidos em venv.

## Riscos encontrados e tratamento

| Problema | Correção | Limite residual |
|---|---|---|
| Rodadas fora da pasta FDE | pacote único e links internos | descoberta por agente precisa de piloto |
| Leitura cortada parecia completa | cursor por unidade/caráter e fonte | mudanças da fonte exigem reinício |
| Inventário parcial considerado completo | omissões, limites e cobertura explícitos | listagem não é snapshot transacional |
| Fórmula confundida com resultado | fórmula/cache separados, sem execução | cache pode estar ausente/desatualizado |
| DOCX perdia separação das tabelas | blocos e linhas com localizador | layout e mesclas exigem visual |
| PDF escaneado parecia vazio | páginas sem texto e OCR opcional | imagem/texto incorreto exigem conferência |
| Extração travada ou Office muito expandido | timeout, tamanho e limites de ZIP | sem sandbox/limite rígido de RAM |
| Biografia do autor indo ao cliente | método genérico separado do perfil | revisão do material enviado continua necessária |
| Arquivamento por ausência de prazo | classificação pelo resultado/estado | ambiguidade exige contexto humano |
| Instalação dependia de improvisação | diagnóstico e setup isolado explícito | rede/permissões/sistema do cliente variam |

## Revisão do retorno externo

Auditoria externa repetiu 36 testes e relatou 27 cenários, sem provar 63 resultados independentes. Instruções maliciosas testaram script, não agente; PDF de 50 mil páginas e RAM máxima não foram validados.

Revisão anterior: 40 passaram em Python 3.11.15, incluindo TXT de 2.000 linhas, XLSX de 1.000 e PDF de 100 páginas. Conteúdo/hashes conferidos; não mede capacidade máxima.

O leitor XLSX detecta colunas omitidas mesmo com dimensão declarada incorreta. Limite de colunas restringe saída, não memória do parser.

validate.py verifica estrutura e links locais, não YAML completo, wikilinks ou verdade das notas. Confira contra evidências; não imponha cinco seções por nota.

## Critério de conclusão

Extração textual não significa compreensão total. Um arquivo pode estar lido textualmente e ainda precisar de revisão de imagens, tabelas, gráficos, revisões ou fórmulas. O pacote não afirma acurácia universal, 80% de cobertura ou compatibilidade já testada com todos os agentes.

Histórico: em 27/09, 44 passaram e 4 foram pulados; primeira revisão de 29/09, 45 passaram e 4 foram pulados. Faltava PyYAML para o validador adicional.

Revisão de 29/09: 55 passaram, nenhum pulado; originais separados, metadados de chats, links, symlinks e raiz inexistente. Os 36 Markdown e o validador da skill-creator passaram.

Pacote distribuído: consulte seu `RELEASE.json` para o resultado daquela construção. A instalação pode ter revisões posteriores; não atribua a elas os hashes ou testes do ZIP antigo. Há testes integrados em acervo fictício, recuperação de checkpoint em processo novo, UTF-8 inválido, raiz ausente, proteção de saída e integridade do ZIP. São testes técnicos, sem LLM. Casos de agente, Windows, conectores e SLM ficam para uso no ambiente de destino, não para declarar a construção incompleta.

Revisão ponta a ponta: captura incremental com prefixo SHA-256 e commit explícito, limites/cursor de OCR e transcrição, YAML seguro e saídas JSON protegidas. O Q&A ganhou ciclo de espera e fallback por número. Testes técnicos não verificam a interface visual dos cards; o executor deve demonstrar esse canal no próprio ambiente.

## Base técnica consultada

O desenho usa recursos sob demanda e testes conforme [Agent Skills](https://agentskills.io/skill-creation/best-practices).

[pypdf](https://pypdf.readthedocs.io/en/stable/user/extract-text.html): texto e OCR. [pdfplumber](https://github.com/jsvine/pdfplumber): tabelas. [openpyxl](https://openpyxl.readthedocs.io/en/stable/api/openpyxl.reader.excel.html): fórmulas e cache.

Não se presume superioridade universal de YAML ou “RAG 3.0”.
