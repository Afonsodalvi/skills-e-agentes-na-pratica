# SK.01 · Examine antes de instalar

Um laudo para decidir se uma skill entra ou não no seu projeto.

Abra `laudo.html` no navegador.

## Rode

```bash
python3 -m venv teste
source teste/bin/activate
pip install skillspector
skillspector --version
skillspector scan pasta-da-skill --no-llm
```

## O que esperar

O verificador aponta linhas suspeitas. Abra cada uma, escreva o que ela faz e registre a decisão em `laudo.html`. Os relatórios que rodamos estão em `../laudos/`.

## Cuidado

A nota não decide sozinha. Zero apontamento não é certificado de segurança.
