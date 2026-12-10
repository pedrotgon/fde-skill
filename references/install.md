# Instalar uma única FDE

O ZIP contém `fde/`, sem Vault, perfil, credenciais ou Python instalado. Preserve a instalação anterior fora da descoberta antes de substituir a pasta inteira. Não misture arquivos de pacotes distintos nem mantenha skills paralelas com o mesmo nome. `RELEASE.json` identifica cada construção por hashes, mesmo com `metadata.version` preservada.

## Antigravity como executor

Confira o diretório de descoberta na edição instalada e coloque ali somente `fde/`. Consulte a [documentação oficial](https://antigravity.google/docs/skills); caminhos variam por edição. Não espalhe cópias por tentativa. Confira se o agente encontrou e leu o `SKILL.md` deste pacote; não presuma que `/fde` existe. Alternativa: peça explicitamente para usar a FDE no caminho instalado.

Reutilize o caminho do Vault pelo mapa existente, objetivo e alcance autorizado. O executor abre seu `index.md`, lê só o necessário e segue [o contrato das rodadas](round-contract.md). Uma nova sessão não herda arquivos ou ferramentas por estar no mesmo aplicativo.

Confira leitura de arquivos, terminal, Python, conectores e perguntas nativas. `ask_question` não é garantia; siga [cards](question-cards.md). Sem terminal, use recursos nativos com evidência, sem alegar execução dos scripts. Sem escrita, não salva checkpoints. Conectores e credenciais não acompanham a skill. Não altere instruções globais, permissões ou instalações por conta própria. Descoberta da skill não autoriza acesso ao computador inteiro.

## Python e documentos

Use Python 3.10+ disponível: `python3`, `python` ou `py -3` conforme o sistema. Substitua `FDE` pelo caminho absoluto da instalação; use aspas em caminhos com espaços. Não dependa do diretório atual do terminal.

```sh
python "FDE/scripts/doctor.py"
python "FDE/scripts/inventory.py" "RAIZ" --max-depth 0 --entries
python "FDE/scripts/read_file.py" "ARQUIVO" --max-units 30
python "FDE/scripts/search_vault.py" "VAULT" "consulta"
```

Diagnóstico não instala nada. Inventário, TXT/CSV, DOCX/PPTX básicos usam biblioteca padrão. PDF precisa de pypdf; XLSX de openpyxl. Use leitor nativo equivalente quando disponível e rastreável. [Leitores](document-readers.md) detalha cursores e limites. Prepare ambiente isolado só quando necessário e autorizado:

```sh
python "FDE/scripts/setup.py" documents --venv "AMBIENTE"
python "FDE/scripts/setup.py" documents --venv "AMBIENTE" --apply
```

Depois use o Python desse ambiente: bin/python em Mac/Linux ou Scripts/python.exe no Windows. Reexecute doctor.py e um exemplo conhecido. setup.py instala bibliotecas públicas pelo pip, com faixas de versão; não baixa modelos nem altera Python global. Uma nova versão dentro da faixa pode mudar comportamento: rode os testes depois de atualizar.

Perfis: vault (PyYAML), documents (pypdf/openpyxl), pdf-tables (pypdf/pdfplumber), images (Pillow), speech (Faster-Whisper portátil), speech-mlx (Turbo e Qwen no M5). Áudio requer [motores, modelos e perfil](audio-engines.md). Texto/captura usam biblioteca padrão. Instale só o necessário.

## OCR e mídia opcionais

Poppler/pdftoppm e Tesseract são necessários para OCR PDF; confira idiomas com tesseract --list-langs. FFmpeg/ffprobe atende mídia. Use gerenciador existente e fontes oficiais; explique instalação solicitada. Não instale gerenciadores, modelos de gigabytes ou eleve privilégios silenciosamente. Sem permissão/ferramenta, registre a lacuna e continue nos formatos disponíveis.

Uma assinatura de modelo não implica terminal, conector ou instalação de pacotes. No cliente, confirme essas capacidades. Conexões Drive/Notion pertencem ao ambiente e não acompanham o ZIP.

## Atualização e primeiro comando

Confira o ZIP sem extrair nem executar seu conteúdo:

```sh
python "FDE/scripts/release.py" verify "PACOTE.zip"
```

Hashes detectam alteração e identificam o pacote, não autenticam seu autor. [Validação](validation.md) explica a construção reproduzível; dependências de testes não são obrigatórias no uso comum.

Peça para usar a FDE. Resultado esperado: reaproveita contexto, sem questionário genérico ou varredura ampla; na retomada, entrega Snapshot breve. Uma decisão pendente bloqueia só a ação dependente. Construir este pacote não executa as rodadas no acervo nem instala a skill em outro agente.
