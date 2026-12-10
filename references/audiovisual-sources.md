# Base do alinhamento audiovisual

Consulta: 6 de outubro de 2026. Recuperados os dois resultados públicos de search_web e o card de conclusão do Antigravity IDE, passos 189 a 193 da sessão 83997baf-d636-4b92-9a4f-4e6fd7186d47. A pesquisa apresentou modelos multimodais, busca por embeddings e transcrição combinada com cenas. Era levantamento de alternativas, sem comprovação de execução local.

## Fontes primárias conferidas

- [Adobe: edição baseada em texto](https://helpx.adobe.com/uk/premiere/desktop/edit-projects/edit-video-using-text-based-editing/overview-of-text-based-editing.html): transcrição contém metadados de tempo e acompanha clipes na linha do tempo. Fundamenta manter texto e vídeo ligados ao mesmo relógio.
- [Adobe: detecção de cortes](https://helpx.adobe.com/au/premiere/desktop/edit-projects/change-clip-sequence/detect-edit-points-using-scene-edit-detection.html): identifica pontos de edição. Não demonstra, por si só, compreensão do conteúdo das cenas.
- [Google: compreensão de vídeo](https://ai.google.dev/gemini-api/docs/video-understanding): permite raciocinar sobre áudio e imagem, localizar momentos e configurar recortes/amostragem. A existência de um modelo multimodal não garante percepção de todo evento breve.
- [Twelve Labs: embeddings de vídeo](https://docs.twelvelabs.io/docs/guides/create-embeddings/at-scale/video): representa modalidades e oferece segmentação temporal adaptada a mudanças de cena. É recurso de recuperação; similaridade não é prova de fidelidade.

## Decisão para a FDE

Adotar primeiro um registro auditável por intervalo: fala, imagem, som, relação e evidência. Usar transcrições existentes e análise visual localizada, ampliando observação onde necessário. Modelo nativo pode auxiliar quando realmente disponível e autorizado. Embeddings só se justificam para busca em escala com ganho demonstrado; não são pré-requisito para analisar um vídeo.

Não incorporadas como fatos as alegações genéricas de superioridade ou “estado da arte” do resumo de busca do IDE. Capacidade de receber áudio e vídeo precisa ser conferida no produto, modelo e ferramenta efetivamente disponíveis, não pelo nome comercial.

## Estado da implementação

O protocolo foi incorporado à skill. Não foi instalado um serviço multimodal nem implementado um detector automático de cenas. A extração existente continua sendo amostragem de até 12 quadros. Esta atualização não certifica os vídeos do Inbox como analisados; a aplicação requer evidências reais conforme o protocolo.
