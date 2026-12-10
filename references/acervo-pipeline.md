# Varredura abrangente, leitura e saída do Inbox

## Contrato

Fidelidade e cobertura demonstrada prevalecem sobre velocidade. Na implantação abrangente, percorra todas as raízes autorizadas. Fonte local, conta conectada e dispositivo exigem alcance e acesso próprios. Não presuma acesso administrativo nem contorne permissões.

Cada arquivo dentro do teto e com leitor suportado deve ser lido até concluir os cursores; extração não comprova análise. Teto padrão: 200 MB na convenção binária dos scripts, 209.715.200 bytes. Teto deste fluxo, ajustável para baixo. Não aumente sem nova definição de alcance/capacidade.

Acima do teto, não abra para extrair nem calcular hash. Registre tamanho, fonte, estado NÃO ANALISADO, motivo e encaminhamento pendente. Não envie a outra IA automaticamente nem presuma capacidade do destino. Formato sem suporte, leitura parcial, fonte alterada e erro têm estados próprios. Nome, data e hash não sustentam afirmações sobre conteúdo. Informações de outra fonte conservam proveniência própria.

## Coordenador local

`scripts/acervo.py` complementa `inventory.py` e `triage.py`. Grava JSON derivado apenas no destino autorizado, fora das raízes lidas. Originais intactos. Exemplos:

```sh
python acervo.py init --state /saida/acervo.json /raiz/autorizada
python acervo.py discover --state /saida/acervo.json --max-items 1000 --seconds 30
python acervo.py read --state /saida/acervo.json /raiz/autorizada/documento.txt
python acervo.py report --state /saida/acervo.json
```

Repita discover enquanto houver fila; a fila restante é persistida por item. Credenciais, symlinks e arquivos especiais são exclusões explícitas. Pastas técnicas entram no inventário; leitura por função segue [política técnica](technical-folders.md). `--include-generated` é mantido por compatibilidade; não é necessário para listar essas pastas. Diretórios são listados por inteiro antes de enfileirar filhos; limites de tempo são cooperativos, não interrompem essa listagem. Estado cresce com o acervo: avalie desempenho em piloto.

Execute read por arquivo elegível até acabar o cursor. Leia e interprete blocos JSON com fonte, versão, localizador, avisos e hash para produzir notas autorizadas. Preserve OCR/modelo entre blocos. Opções de planilhas, codificação e tabelas usam read_file.py: confira cobertura antes de registrar equivalência. Recibos externos exigem reconciliação com o estado.

`refresh` reinicia descoberta das raízes, mantém recibos apenas de versões iguais e reabre fontes alteradas. Alterações concorrentes exigem conferência. Erros e exclusões impedem declarar cobertura integral. `report` mostra pendências e detecta fontes ou notas alteradas; discovery_finished não significa analysis_complete.

## Inbox

Saída de 0 Inbox para 1 Projects, 2 Areas, 3 Resources ou 4 Archives exige leitura/análise integral da versão atual e notas pertinentes concluídas e conferidas. Destino conhecido, amostra ou encaminhamento não liberam. Fora do teto continua pendente até processamento adequado.

```sh
python acervo.py analyze --state /saida/acervo.json /raiz/autorizada/documento.txt --notes /vault/nota.md --confirm-analyzed --confirm-reviewed
python acervo.py check --state /saida/acervo.json /raiz/autorizada/documento.txt
```

Análise exige evidência e notas conferidas. Áudio segue [transcrição e revisão](audio-transcription.md): recibo ligado à gravação e às notas, cobertura integral e alertas reconciliados. `confirm-reviewed` sozinho não libera áudio. Recibos anteriores sem contrato são recusados. Não edite avisos ou hashes para contornar falhas. `restart --reason MOTIVO --confirm-restart` arquiva o recibo anterior e reabre leitura sem alterar originais. Revisão declarada não prova compreensão ou escuta honesta.

Check recusa fonte não analisada, versão alterada ou evidência/nota modificada. Não move arquivos nem concede autorização: o agente deve executar check imediatamente antes de qualquer saída do Inbox e não mover se falhar. Não bloqueia comandos externos de outros programas. Alteração posterior exige atualizar análise; arquivo permanece no local e a análise é reaberta, sem retorno automático ao Inbox.

Vídeo sem áudio usa [recibo visual separado](visual-review.md) com `--visual-review`. Preserve a extração original. Texto inserido manualmente no recibo mecânico é recusado, mesmo com hashes recalculados.
