# Leitores · execução e limites

Use caminho absoluto da skill e do arquivo. Os exemplos mostram `python` e `scripts/` por legibilidade; substitua pelo executável e caminho reais. Os scripts não escrevem no original. JSON sai no terminal; salvar saída requer escopo autorizado.

```sh
python scripts/doctor.py
python scripts/analyze_folder.py PASTA --max-files 5
python scripts/read_file.py arquivo.txt --max-units 50
python scripts/read_file.py arquivo.docx --max-units 30
python scripts/read_file.py arquivo.xlsx --sheet Receitas --max-units 50
python scripts/read_file.py arquivo.pdf --max-units 5 --tables
```

analyze_folder.py reúne inventário e primeira leitura dos formatos prioritários. O padrão é cinco arquivos; a saída explicita pendências e cobertura. Ele não substitui a continuação de cada documento nem decide importância. Use read_file.py nos itens restantes para não repetir sempre os primeiros.

## Continuação sem perder trechos

A unidade é linha em TXT, registro em CSV, bloco/linha de tabela em DOCX, linha de planilha em XLSX e página em PDF. `--start-unit` começa em 1; `--start-char` começa em 0 dentro dessa unidade. `next_cursor` informa a continuação. Reuse reader_options e `--expected-version` com source_version. O cursor só vale para a mesma fonte e opções. Se uma linha/tabela vier dividida, reúna os fragmentos da mesma unidade antes de interpretar seus campos; não trate JSON textual cortado como registro completo.

`--max-chars` limita o texto retornado, não a memória de uma biblioteca. O padrão é 20.000 caracteres e 30 unidades. `--timeout` limita tempo do processo (120 s); `--max-file-mb` limita tamanho de entrada (200 MB). ZIP Office tem limite adicional de expansão. Isso reduz custo, mas não é uma sandbox contra arquivos maliciosos nem limite rígido de RAM.

## Formatos prioritários

- TXT/MD: linhas preservadas; UTF-8/BOM e UTF-16/BOM. Falha de codificação não vira texto corrompido silencioso; use `--encoding cp1252` se a origem justificar.
- CSV/TSV: preserva campos e registros com aspas/quebras internas. Separador detectado ou `--delimiter ';'`. Não executa fórmulas nem infere tipos monetários.
- DOCX: parágrafos, tabelas e partes auxiliares. Localizador por bloco, não página, porque paginação depende de renderização. Células mescladas, revisão e layout exigem conferência.
- XLSX/XLSM: requer openpyxl. Aba, linha, célula, tipo, fórmula e cache separados. Inclui abas ocultas. Não recalcula fórmulas, carrega links externos nem executa macros. Limite padrão: 256 colunas; ajuste `--max-columns` se houver omissão. Datas refletem a interpretação da biblioteca, confira formato/unidade na fonte.
- PDF: pypdf para texto; `--layout` conserva espaçamento aproximado. `--tables` usa pdfplumber, com revisão humana/visual das células relevantes. `--ocr --ocr-language por+eng` usa Poppler/Tesseract somente nas páginas sem texto; texto existente incorreto não é detectado automaticamente.

## Interpretação da saída

`status=extracted` significa extração do escopo textual, não compreensão completa. `partial` e next_cursor exigem continuação. `needs_review` indica ausência de conteúdo textual útil. `error`/`unsupported` retornam código 2. Consulte warnings, columns_omitted, pages_without_text e requires_visual_review.

OCR de imagem tem cursor por unidade/caráter; pode recalcular extração ao continuar. Áudio exige [transcrição integral vinculada e revisão](audio-transcription.md): prepare os motores autorizados por equipamento e configure saída JSON. Cursores reutilizam o JSON sem repetir reconhecimento. Quadros são amostra, não cobertura integral. Vídeo exige [alinhamento audiovisual](audiovisual-alignment.md). Texto exportado em atualização: [incremental](incremental.md).

source_version é assinatura de metadados para detectar mudanças comuns, não hash do conteúdo. source_unchanged compara tamanho/data/inode antes/depois; não é prova criptográfica. Para validar cópias use SHA-256 separado.

DOC/XLS/ODF e formatos proprietários são inventariados, mas não têm leitor profundo neste pacote. Use acesso nativo/exportação autorizada. Imagens exigem conferência visual; fala em áudio/vídeo exige transcrição.
