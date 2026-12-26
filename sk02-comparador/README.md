# SK.02 · Mesma conta, outra tela

Um comparador de preço por quilo ou litro, antes e depois da skill de interface.

Abra `comparador.html` no navegador.

## Rode

```bash
python3 -m pip install playwright
python3 medir.py comparador.html
```

## O que esperar

`medidas.txt` traz o que medimos: os resultados foram iguais nas duas versões. A altura do menor alvo de toque passou de 34 para 48 px. Os campos de preço e quantidade tinham 34 px na primeira versão. `medir.py` precisa de `pip install playwright` e do Chrome.

## Cuidado

O comparador e a medição funcionam sem instalar a skill. O exame local da versão 320c80e ficou incompleto. Enquanto o exame estiver incompleto, use apenas o comparador local. Deixe a skill sem instalar. Mude a tela sem mudar a conta. Guarde os resultados antes de mexer.
