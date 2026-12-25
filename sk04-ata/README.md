# SK.04 · Quem ficou de fazer o quê

Uma tabela de tarefas com dono, prazo e página.

Abra `tarefas.html` no navegador.

## Rode

```bash
npx skills add NousResearch/hermes-agent --skill meeting-action-items -a claude-code --copy
```

## O que esperar

Pedido usado: "Leia ata-29.txt. Liste decisões, propostas e tarefas, com dono, prazo e página. Não crie nada fora deste arquivo." A resposta está em `resultado-do-agente.md`: cinco tarefas, duas com dono, nenhuma com prazo.

## Cuidado

Sugestão não é tarefa, e estimativa não é prazo. A ata é pública; trocamos o nome das pessoas pelo órgão.
