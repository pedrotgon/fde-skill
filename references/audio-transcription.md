# Áudio: transcrever, conferir e só então analisar

A IA transcreve e confere. Escuta humana só esclarece trechos realmente incertos após tentativas automáticas; não exija ouvir a gravação inteira.

Transcreva toda fala de áudio e vídeo. Entregue [integral único, partes e nota principal](transcript-delivery.md). Sem cobertura integral, declare PARCIAL. Vídeo sem áudio exige constatação técnica; revise os quadros.

## Origem e cobertura

Preserve JSON integral separado das notas, em destino autorizado, com `fde-audio-transcription-1`: SHA-256 do áudio, duração, motor, modelo, idioma e processamento integral e segmentos com `start_seconds`, `end_seconds`, `text` e `diagnostics`. Preserve métricas disponíveis; Qwen não fornece confiança do Whisper. Métricas não são certeza.

Siga os [motores por equipamento](audio-engines.md): M5 usa Turbo e Qwen via MLX; outros usam Faster-Whisper Small CPU INT8. Compare piloto com a gravação. Não baixe modelos nem envie gravações a novos destinos sem autorização. Acima de 200 MB, registre pendência sem abrir para hash ou transcrição.

```sh
python scripts/acervo.py read --state /saida/acervo.json /origem/audio.m4a --audio-language pt --audio-transcript /saida/audio-v1.json --timeout 3600
python scripts/audio_contract.py /saida/audio-v1.json --source /origem/audio.m4a
```

Use caminhos absolutos e o ambiente dos motores. `--whisper-model` legado reutiliza texto histórico. Conclua todos os cursores do JSON integral.

## Conferência pela IA e exceção humana

Antes de emitir recibo, aplique [evidência de revisão](audio-review-evidence.md). Ausência de texto reconhecido não comprova silêncio.

Leia toda a transcrição e confira contra a gravação com recursos de áudio disponíveis. Registre cobertura efetiva, ferramenta e resultado, incluindo silêncio. Não confunda leitura do texto, hash, confiança alta ou concordância entre modelos com prova de fidelidade.

Repetição, baixa confiança, lacunas, mudança de idioma e contradição acionam primeiro revisão automática localizada: reprocessar o trecho, comparar alternativas e consultar a gravação. Use outro motor apenas se disponível e autorizado. Limite a duas tentativas adicionais por trecho; sem ganho, registre a dúvida em vez de repetir indefinidamente. Alerta sozinho não exige humano.

Se a fala continuar ambígua ou inaudível, peça ajuda somente nos intervalos afetados. No Q&A, primeiro explique o que foi compreendido e o que permanece incerto; depois indique arquivo, tempo inicial/final e alternativas plausíveis, se houver. Não invente fala pelo contexto. Se nem o humano compreender, mantenha inaudível; não force certeza.

Processe o restante e registre pendências. Não declare análise integral nem libere movimentação enquanto houver incerteza relevante. Ausência de ferramenta ou acesso é limitação técnica: descreva-a e procure alternativa autorizada, sem converter automaticamente isso em obrigação de escuta humana integral.

## Revisão documentada

O recibo `fde-audio-review-1`, no destino autorizado, contém:

- `source_sha256` e `transcript_sha256` atuais.
- `method: source_listening`: nome legado para conferência contra a gravação; admite IA com acesso efetivo ao áudio. `reviewer` identifica agente e ferramenta, ou pessoa quando ela de fato participou. Não atribua revisão ao usuário por padrão.
- `reviewed_intervals`: tempos realmente conferidos, cobrindo a gravação para conclusão integral. Processamento automático não pode ser rotulado como escuta humana.
- `uncertainties`: vazio só quando resolvidas.
- `findings`: todos os IDs recalculados, resolução `confirmed_from_audio` ou `confirmed_silence` somente quando sustentada por evidência localizada. Achados não resolvidos mantêm `uncertainties` e impedem aprovação. Silêncio resolve apenas intervalos sem texto. Erro de reconhecimento exige nova versão corrigida.
- `notes`: caminhos absolutos e hashes das notas conferidas.

Use `acervo.py analyze ... --audio-review /saida/revisao.json`. `confirm-reviewed` sozinho não libera áudio. Nunca edite avisos, hashes ou recibos para contornar recusa. Texto antigo exige correspondência com a gravação e alinhamento. Preserve versões; `acervo.py restart --reason MOTIVO --confirm-restart` reabre a fonte sem alterar originais.

Hashes provam identidade, não compreensão. Não invente cobertura, revisão ou métricas. Conferência pela IA não exige recibo humano.
