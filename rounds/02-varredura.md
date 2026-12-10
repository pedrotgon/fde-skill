# Rodada 2 · varredura e mapa do acervo

Entrada, saída e parada: [contrato](../references/round-contract.md). Execução: [varredura retomável](../references/acervo-pipeline.md).

Na implantação abrangente, inventarie todas as raízes autorizadas, não apenas fontes prioritárias de uma tarefa. Em pedido pontual, mantenha o escopo solicitado. Identifique dispositivos, pastas e contas, alcance permitido e exclusões. Nenhuma conexão ou permissão administrativa é presumida.

1. Confira capacidades com doctor.py em ambiente novo. Não instale leitores só para listar metadados.
2. Use acervo.py init com raízes locais e estado fora delas; discover percorre por lotes com fila persistida. Repita até terminar a fila. Pastas técnicas são inventariadas; leitura segue [a função verificada](../references/technical-folders.md). Conteúdo recriável confirmado pode ficar fora da leitura; conteúdo pessoal ou incerto permanece no alcance. Sensíveis e links omitidos ficam explícitos.
3. inventory.py continua útil para inspeção e contagens pontuais. Sua paginação não é retomada persistente nem snapshot. Hash é comparação de bytes, sem análise semântica, e não abre arquivos acima de 200 MB.
4. Registre caminhos, formatos, tamanhos, datas, inacessíveis e omissões. triage.py sugere ordem da leitura, nunca exclui itens do escopo abrangente nem autoriza descarte.
5. Toda fonte elegível, sem exclusão técnica confirmada, deve passar por leitura na rodada 3 até concluir os cursores. Localizar não é analisar. Acima de 200 MB, marque NÃO ANALISADO por limite e encaminhamento pendente; não resuma por inferência.
6. Drive, Notion e outros serviços requerem conectores ou acesso local autorizado. O coordenador local não inventaria automaticamente conteúdo nativo remoto. Registre essa cobertura separadamente.

Entrega: raízes, contagens, exclusões, erros, fila restante e próxima leitura. Fila vazia comprova fim da descoberta daquele percurso, não análise concluída nem ausência de mudanças. O relatório separa coverage_complete de analysis_complete. Malware exige ferramenta especializada; estes scripts não são antivírus.
