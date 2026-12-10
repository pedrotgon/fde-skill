# FDE: fontes e ambientes

A organização em todas as fontes segue [PARA](para.md). [Vault](vault.md) define a relação entre notas e originais. No Notion, categorias podem ser propriedades/relações existentes; não é obrigatório recriar tudo como árvore de pastas.

Em implantação por pilares, use [aceitação por fonte](acceptance.md): registre acesso comprovado, critérios de demonstração e aprovação do cliente separadamente.

## Computador: macOS e Windows

- O operador escolhe a pasta de origem. Para varredura pessoal, `~` aponta à pasta do usuário atual (`/Users/nome` no macOS; `C:\Users\nome` no Windows). Não presuma acesso a outras contas nem ao disco inteiro.
- Comece com profundidade 0 (topo); aprofunde pastas relevantes. `scripts/inventory.py` usa `pathlib`, ignora links simbólicos e informa pastas omitidas e erros. A opção `--include-generated` inclui dependências e caches técnicos quando necessário.
- Use o Python disponível (`python3`, `python` ou `py -3` conforme o ambiente). Se não houver Python, peça ao agente que apresente instalação apropriada para o sistema e suas permissões; a skill não executa instalador silenciosamente.
- `scripts/doctor.py` informa se leitores opcionais e FFmpeg estão disponíveis. Instale apenas o módulo que o arquivo selecionado exigir. Não exija FFmpeg para analisar TXT ou PDF.

## Google Drive

- Se o Drive estiver sincronizado, trate a pasta local como fonte; confirme se arquivos sob demanda estão realmente disponíveis antes de ler conteúdo.
- Se houver conector/API, use IDs, nomes, MIME, datas e hierarquia sem copiar tudo para o computador. Google Docs, Sheets e Slides são formatos nativos: leia pelo conector ou exporte para formato apropriado quando autorizado. Uma exportação pode perder comentários, fórmulas ou layout; marque o limite.
- O inventário local não acessa contas em nuvem por conta própria. Uma conexão no Codex não transfere credenciais ao Claude Code ou Gemini.

## Notion

- Use conector ou exportação autorizada. Preserve ID da página, título, propriedades, relações e data; registre limites de conteúdo não acessível. Leia [adaptador Notion](notion-adapter.md) antes de mapear YAML.

## Canva

- Use conector quando disponível; caso contrário, peça acesso a uma exportação apropriada. PDF mostra páginas, PPTX ajuda a recuperar texto, PNG mostra aparência. Nenhum desses formatos garante comentários, elementos editáveis ou histórico completos. Registre a origem e as perdas.

Em todas as fontes, análise é somente leitura. Arquivos de saída, cópias, renomes, movimentos, instalação e exclusão seguem o alcance autorizado pelo usuário.
