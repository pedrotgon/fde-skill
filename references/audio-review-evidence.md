# Evidência antes de aprovar revisão de áudio

Use com audio-transcription.md antes de escrever notas, recibos ou liberar Inbox. A execução de um transcritor não comprova revisão contra a gravação.

## Silêncio e lacunas

Ausência de segmentos, texto vazio, no_speech_prob ou baixa energia não comprovam silêncio. Música, ruído e voz não reconhecida podem estar presentes. Não transforme “sem fala reconhecida pelo motor” em “sem som” ou “silêncio confirmado”.

confirmed_silence exige conferência do intervalo afetado na fonte com recurso de áudio e evidência localizada. Registre fonte e versão, início/fim, ferramenta realmente executada, resultado bruto ou registro de conferência e o que ele sustenta. ASR sozinho não sustenta essa resolução. Sem recurso adequado, mantenha lacuna não resolvida e a limitação técnica.

Se outro resultado indicar possível voz no intervalo, mantenha a divergência aberta até a conferência localizada. Não atribua a mesma justificativa a todos os gaps. Não use silêncio para descartar texto suspeito.

## Proveniência e cobertura

Separe geração, processamento integral pelo motor e revisão efetiva. reviewed_intervals contém somente intervalos realmente conferidos. source_listening é o nome legado para conferência contra o áudio, nunca um rótulo automático para execução do ASR.

Preserve saídas brutas de cada tentativa, motor, parâmetros e localizador do comando/resultado. Não preencha métricas ausentes, tempos ou cobertura por suposição. Compare alternativas como hipóteses, sem tomar concordância entre modelos como prova.

## Percepção nativa disponível

Antes de declarar falta de ferramenta ou pedir escuta humana, confira se o agente autorizado recebe áudio binário. A Gemini CLI documenta áudio nativo por `read_file`; no Antigravity deste ambiente, `view_file` foi confirmado em 11/10/2026. Confirme suporte real de formato e retorno multimodal em cada ambiente. Ler texto ASR não equivale a receber som.

Use somente fonte e destino no alcance autorizado. Preserve motores e saídas locais; a auditoria multimodal tem ferramenta/modelo próprios e não deve ser atribuída ao Whisper ou ao humano. Registre arquivo efetivamente recebido, hash, origem e deslocamento. Revisão de recorte não cobre automaticamente o restante. Dúvida fonética sobre um nome não confirma grafia ou identidade.

[Suporte documentado](https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/file-system.md). A capacidade observada neste ambiente não garante suporte em outra instalação.

## Coerência das notas

Antes de afirmar quantidade, repetição ou padrão temporal, recalcule a observação na versão explicitamente citada. Confira texto exato e intervalos. Uma tentativa antiga pode ter outra contagem: identifique a tentativa e não atribua seu resultado ao JSON vigente.

Exemplo de recusa: JSON com uma ocorrência de uma frase e oito de outra não sustenta nota com “18 repetições da primeira”. “Música” reconhecida pelo motor é texto gerado, não constatação acústica independente.

## Resultado da revisão

Divergência ou evidência insuficiente exige uncertainties explícitas e recibo não aprovado. Preserve o resultado bruto e versões anteriores; corrija notas, recibos e hashes dependentes somente após a correção real. Não altere campos para fazer o validador aceitar.

audio_contract.py confere estrutura, identidade, cobertura declarada e alertas. Ele não comprova verdade da evidência, silêncio ou compreensão. A conferência do executor continua obrigatória. Não invente escuta humana. Peça ajuda apenas para trecho relevante que permaneça realmente ambíguo após as tentativas autorizadas.
