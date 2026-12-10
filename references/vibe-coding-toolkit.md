# Referência: Vibe Coding Toolkit

Use esta referência quando o trabalho FDE envolver construir ou manter software, skills, automações ou harnesses de agentes. Não trate o toolkit como manual do Vault nem como autoridade sobre preferências do usuário.

## Fonte disponível

- Repositório upstream: [soumatheusgomes/vibe-coding-toolkit](https://github.com/soumatheusgomes/vibe-coding-toolkit)
- Cópia local, se existente: descubra pelo mapa do cliente, sem presumir caminho pessoal do autor da skill.

Não copie o repositório para dentro desta skill por obrigação. Ele é uma referência opcional; nenhuma revisão dele é requisito para tratar dados com a FDE.

## O que adaptar à FDE

- Memória em camadas: entrada curta sempre carregável e módulos duráveis consultados só quando relevantes.
- Planejamento antes de mudanças de software: explicitar resultado, limites, arquivos tocados e critério de aceite quando a tarefa for ampla ou ambígua.
- Quality gates proporcionais: validar evidência, links, cobertura e casos reais; não confundir arquivo gerado com melhoria comprovada.
- Consulta Context7 somente para APIs e bibliotecas cujo comportamento atual afete a implementação.
- Aprendizados de falhas entram como casos de teste antes de virarem regras gerais.

## O que não importar por padrão

O toolkit é centrado em desenvolvimento de software, sobretudo Claude Code. Subagentes, hooks, ESLint, proxy de tokens, plugins e suas instalações não são pré-requisitos da FDE. A FDE escolhe a ferramenta mínima disponível e autorizada para cada tarefa.

O repositório é documentação e modelos, não uma biblioteca Python. Não deve ser acrescentado aos requisitos de instalação da FDE. Dependências técnicas continuam definidas pelos perfis opcionais de `scripts/setup.py` e instaladas somente quando necessárias e autorizadas.
