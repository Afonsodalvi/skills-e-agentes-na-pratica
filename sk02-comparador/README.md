# SK.02 · Qual embalagem vale mais

Um comparador de preço por quilo ou litro, antes e depois da skill de interface.

Abra `comparador.html` no navegador.

## Rode

```bash
npx skills add nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max -a claude-code --copy
python3 medir.py comparador.html
```

## O que esperar

`medidas.txt` traz o que medimos: mesmos resultados nas duas versões e botão de 34 px que passou a 48 px. `medir.py` precisa de `pip install playwright` e do Chrome.

## Cuidado

Mude a tela sem mudar a conta. Guarde os resultados antes de mexer.
