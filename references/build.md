# Construção verificável da FDE

Use para manter e distribuir a skill, não para executar suas rodadas no acervo. Preserve o pacote anterior antes de atualizar a instalação existente.

## Ambiente de testes

Use Python 3.10+ e um venv fora da pasta FDE. Instale `tests/requirements-tested.txt` com pip somente dentro do ambiente de construção autorizado. As versões registram o ambiente testado; disponibilidade em outro sistema depende dos pacotes e arquitetura. Não são requisitos do executor comum.

Nos comandos abaixo, substitua `FDE` pelo caminho absoluto da skill e `python` pelo executável desse ambiente:

```sh
python -m venv "AMBIENTE"
```

Depois use `AMBIENTE/bin/python` no Mac/Linux ou `AMBIENTE/Scripts/python.exe` no Windows:

```sh
python -m pip install -r "FDE/tests/requirements-tested.txt"
python "FDE/scripts/release.py" build --output "PACOTE_NOVO.zip" --report "RELATORIO_NOVO.json"
python "FDE/scripts/release.py" verify "PACOTE_NOVO.zip"
```

## Gates do construtor

`release.py build` executa os testes e a validação. Use-o como verificação final ao gerar ZIP. Durante correções, rode somente testes afetados. Não repita a suíte sem mudança ou falha que justifique. Recusa falhas, testes pulados, documentação inválida, saídas existentes e mudança de conteúdo durante a verificação. Todos os testes usam fontes fictícias temporárias, nunca o Vault ou contas do cliente. Preserva versão declarada; identifica a construção pelos hashes do conteúdo.

O ZIP contém somente `fde/`, com instruções, recursos, scripts e testes. Caches, ambientes e pacotes anteriores ficam fora. `RELEASE.json` inclui SHA-256 e tamanho por arquivo, identidade da construção, ambiente, resultado e log dos testes. ZIP e relatório ficam fora da instalação. Datas internas fixas permitem bytes reproduzíveis no mesmo ambiente/evidência; não representam data histórica.

`verify` confere nomes, conjunto de arquivos, tamanho e hashes sem extrair ou executar o ZIP. Recusa alteração de conteúdo, itens ausentes/extras, caminhos inseguros e duplicados. Limite de expansão: 64 MB. Hashes não autenticam o autor; use a origem confiável do pacote.

Uma falha deixa diagnóstico e pode deixar saída parcial. Não distribua essa saída como final. Corrija a causa e escolha novo destino, sem sobrescrever pacotes anteriores por tentativa.

## O que a suíte prova

Leitores, cursores, limites, preservação dos originais, YAML seguro, índice/busca, auditoria e empacotamento. Testes integrados usam fontes fictícias, cartão, recuperação e checkpoint em processos novos. A captura incremental cobre acréscimos, mudança de prefixo, corrupção, interrupção e recusa de commit repetido. Isso prova persistência técnica, não a decisão de um LLM.

Os casos em `tests/strategic_snapshot_cases.json` ficam disponíveis para avaliação posterior do executor. Um teste estrutural de frases não substitui resultado observado. Nativo de cards, compreensão por SLM, Windows e conectores precisam de seu ambiente para homologação de uso. Não são rodadas a executar pelo construtor.
