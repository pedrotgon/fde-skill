# Motores de áudio por equipamento

Política atual de Pedro: português brasileiro como padrão, processamento local e três rotas fechadas. Não ofereça outros modelos, nuvem ou Ollama nesta execução. A preferência não é ranking universal de precisão.

## MacBook M5

Somente duas opções de reconhecimento:

1. Principal: Whisper Large-v3-Turbo via mlx-whisper.
2. Fallback: Qwen3-ASR 1.7B, 8-bit, via mlx-audio.

O perfil automático verifica Apple M5, ARM64 e pelo menos 12 GB de RAM. Não desça silenciosamente para Tiny, Base, Small, Faster-Whisper ou outro modelo neste computador. Falta de capacidade permanece pendência.

Fallback ocorre uma vez após falha técnica ou alertas fortes de repetição/confiança. Não ocorre por simples silêncio ou ausência de diagnósticos. Libere o cache MLX do primeiro modelo antes do segundo. Preserve a tentativa suspeita em JSON separado, ligado por hash; falhas técnicas ficam no histórico. Não combine respostas automaticamente. A comparação vira alerta obrigatório de revisão contra o áudio.

Qwen recebe blocos consecutivos de até 30 segundos, com limite de tokens por bloco. Tempos delimitam o bloco enviado, não palavras alinhadas. Não invente métricas Whisper para Qwen. Blocos faltantes, orçamento esgotado, saída integral vazia ou idioma divergente mantêm pendência. Blocos sem texto exigem conferir silêncio ou omissão.

## Outros computadores

Uma opção: Faster-Whisper Small multilíngue, CPU INT8, batch 1, beam 5, um worker e até quatro threads. Silero VAD usa silêncio de dois segundos e margem de 400 ms. O filtro reduz trabalho sobre silêncio, mas pode omitir fala: intervalos sem texto exigem conferência. Não use modelos `.en` em português. Sem memória/tempo suficiente, registre pendência; não troque para Tiny por conta própria.

O portátil tem compatibilidade prevista para Windows/Linux; nesta atualização só há testes com adaptador simulado. Não declare homologação física em outro equipamento.

## Preparação e execução

Use ambiente isolado fora da skill. `speech-mlx` instala mlx-whisper 0.4.3 e mlx-audio 0.5.7; `speech` instala faster-whisper 1.2.1. Downloads dependem de pedido autorizado e de `--apply`, nunca da leitura de um áudio. FFmpeg/ffprobe continuam necessários. No M5, esta instalação usa `/Users/pedrotgon/.local/share/fde/speech-mlx-20261004/bin/python`; outro executor precisa descobrir seu próprio ambiente.

```sh
python FDE/scripts/setup.py speech-mlx --venv AMBIENTE --apply
python FDE/scripts/speech_models.py prepare --apply
python FDE/scripts/speech_models.py check
python FDE/scripts/acervo.py read --state ESTADO.json AUDIO --audio-transcript AUDIO-v1.json --timeout 3600
```

Substitua `python` pelo executável do ambiente e todos os caminhos por absolutos autorizados. Fora do M5, prepare o perfil `speech` em vez de `speech-mlx`; a escolha do modelo continua automática. `--audio-option fallback` executa diretamente Qwen no M5, em nova saída.

Catálogo: `assets/audio-models.json`, com repositórios, revisões e hashes fixados. `speech_models.py` prepara somente as escolhas do equipamento. O registro local fica em `~/.local/share/fde/audio-models.json`. A execução verifica arquivos, recusa código remoto/modelos alterados e usa bibliotecas em modo offline. Hashes identificam bytes, não fidelidade.

O limite é 200 MB de entrada e quatro horas por gravação. Decodificação, orçamento de tokens e timeout não podem virar saída cortada aprovada. A [revisão integral](audio-transcription.md) continua obrigatória. Modelo ausente/corrompido, falha dupla ou dúvidas não autorizam movimentação do original.

Fontes: [Whisper](https://github.com/openai/whisper), [MLX](https://github.com/ml-explore/mlx-examples/tree/main/whisper), [Qwen via MLX](https://github.com/Blaizzy/mlx-audio/tree/main/mlx_audio/stt/models/qwen3_asr), [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper).
