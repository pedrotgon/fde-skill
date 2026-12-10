# Revisão de vídeo sem áudio

Use quando o leitor confirmar `audio_present: false`. Um vídeo sem fala pode ter conteúdo importante. O resultado original do leitor permanece intacto, com `sections: []` e `status: needs_review`. Não transforme uma descrição de quatro quadros em extração textual integral, nem edite o recibo ou seu hash para liberar o check.

Leia o vídeo com o método de [alinhamento audiovisual](audiovisual-alignment.md). Registre intervalos, mudanças e limites reais. Amostragem esparsa continua parcial; não preencha intervalos longos como completos apenas para cobrir a duração. Reuse quadros válidos e aprofunde onde necessário. O original continua preservado.

## Recibo separado

Produza um JSON `fde-visual-review-1` após a revisão efetiva:

```json
{
  "schema_version": "fde-visual-review-1",
  "source_path": "/caminho/absoluto/video.mov",
  "source_version": "versao_do_leitor",
  "source_sha256": "hash_da_fonte",
  "reviewer": "agente ou operador que conferiu",
  "method": "event_scan_and_visual_review",
  "approved": true,
  "coverage_status": "complete",
  "duration_seconds": 42.051667,
  "unresolved_material_gaps": [],
  "notes": [{"path": "/caminho/nota.md", "sha256": "hash_da_nota"}],
  "intervals": [{
    "start_seconds": 0.0,
    "end_seconds": 42.051667,
    "observed_facts": ["Observacoes reais deste intervalo"],
    "frames": [{"path": "/caminho/quadro.png", "sha256": "hash_do_quadro", "second": 0.0}]
  }]
}
```

O exemplo mostra o formato, sem comprovar revisão. Adapte intervalos e quadros ao conteúdo. `method` aceita também `direct_playback`, somente quando houve reprodução efetivamente observada. Lacunas materiais mantêm `coverage_status: partial` e `approved: false`, impedindo saída.

Conserve quadros PNG sem resize ou recompressão. `second` é o instante solicitado ao ffmpeg na fonte original. A verificação reextrai cada quadro no tempo declarado e compara seus pixels. Quadro de outra fonte não é aceito mesmo com hash recalculado. A interpretação e a declaração de cobertura continuam sob responsabilidade do operador; pixels corretos não provam compreensão.

```sh
python acervo.py analyze --state /saida/acervo.json /fonte/video.mov --notes /mapa/nota.md --visual-review /saida/revisao-visual.json --confirm-analyzed --confirm-reviewed
python acervo.py check --state /saida/acervo.json /fonte/video.mov
```

Recibo, notas, quadros ou fonte alterados bloqueiam o check. Caminho alterado exige reconciliação explícita, preservando o recibo anterior e a proveniência. O contrato exige ffmpeg e Pillow. Vídeo com áudio segue o contrato de áudio existente; este recibo não substitui sua revisão.
