# agente-antigravity

Skill do Claude Code para montar agentes na nuvem com os **Remote Agents e Automations do Google Antigravity**, com memória persistente no **Mem0 Cloud**.

Você manda a ideia de um agente. A skill avalia se ela cabe no modelo, avisa ou pergunta o que precisa mudar e, depois do seu OK, cria o que for preciso: repositório, arquivos no Drive, plugins, segredo de rede, rotina, Automation e as provas de que cada peça funciona.

## O que ela faz

1. Avalia a ideia contra os limites provados do modelo (máquina nova a cada conversa, memória só de fora, cota, o que ainda não foi testado).
2. Pergunta uma coisa por vez, ou avisa quando a ideia bate num limite.
3. Mostra um plano em tabela e espera a aprovação.
4. Monta tudo e roda as provas mínimas, com saída real.
5. Também edita agente existente e ajuda a depurar erro 401/403 do agente.

## Como instalar

Copie `SKILL.md` para uma pasta chamada `agente-antigravity` dentro das skills do Claude Code (por exemplo `~/.claude/skills/agente-antigravity/SKILL.md`).

## O que você precisa ter

- Conta Google com Remote Agents do Antigravity liberados (testado no plano Google AI Pro).
- Chave do Mem0 Cloud (plano grátis). A chave é colada por você no painel; a skill nunca a digita.
- GitHub com a CLI `gh` autenticada.
- Um projeto de agentes com `AGENTS.md`, uma pasta `rotinas/` e uma skill de memória chamada `memoria-mem0` (o script `memoria.py` que a skill cita **não está neste repositório**).

## Limites

- Tudo foi provado em uma única conta, em 12 e 13/12/2026. O Antigravity muda rápido; confira antes de confiar.
- **Provado em 13/12/2026:** uma Automation agendada rodou sozinha à 1h com o computador desligado, gravou na memória do Mem0, acrescentou uma linha num Google Doc e deu push numa branch (uma noite só).
- Ainda **não provados**: rodar em dias seguidos sem pular, o agente escrever no Drive qualquer coisa que não seja um Google Doc, push na `main` (o GitHub recusou) e navegador web dentro de uma Automation (em conversa normal funciona). A skill manda criar a prova antes do agente quando a ideia depende de um desses.
- A skill foi escrita em português e com as preferências de quem a criou (uma pergunta por vez, decisão em aberto sem recomendação). Ajuste ao seu jeito.
- Projeto pessoal, sem ligação com o Google, o Antigravity ou o Mem0.
