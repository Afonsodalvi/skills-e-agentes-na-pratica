# SK.08 · A peça apanha aqui dentro

Uma matriz de revisão e um conferidor de citações.

Abra `matriz.html` no navegador.

## Rode

O exercício funciona só com o Python, sem instalar a skill e sem chave.

```bash
python3 conferir_citacoes.py teste.md --autos fonte.txt
python3 conferir_citacoes.py desafio.md --autos fonte.txt
```

A nota de risco de 100 em 100 na revisão 74dce85 indica que você deve evitar a instalação. Para reproduzir só a análise estática, use uma pasta isolada e o SkillSpector 2.14.0.

```bash
git clone https://github.com/Afonsodalvi/redator-adversarial-plus
git -C redator-adversarial-plus checkout --detach 74dce85
skillspector scan redator-adversarial-plus --no-llm
```

## O que esperar

No primeiro arquivo, uma citação literal, uma quase literal e uma não localizada. No desafio, a citação é literal e a conclusão está errada. O programa não percebe, você precisa perceber.

## Cuidado

Use só documentos públicos ou autorizados. A skill ajuda a revisar; quem assina a peça responde por ela. Temos a ementa e o artigo, não os autos.
