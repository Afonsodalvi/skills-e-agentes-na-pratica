# SK.06 · O vigia de preço

Um vigia que lê uma página por dia e só avisa quando a oferta serve.

## Rode

```bash
npx skills add NousResearch/hermes-agent --skill product-price-monitor -a claude-code --copy
python3 ingenuo.py pagina-2026-12-25.txt
python3 vigia.py --pagina pagina-2026-12-25.txt
python3 -m pytest -q test_vigia.py
python3 vigia.py
```

## O que esperar

O apressado anuncia o livro por R$ 0,00. O nosso responde "silêncio: versão impressa fora de venda". Troque o produto, o limite e o frete em `ficha.json`. Para agendar às 8h: `0 8 * * * python3 ~/vigia/vigia.py >> ~/vigia/diario.txt`.

## Cuidado

Leia o robots.txt e os termos do site antes de agendar. Cada loja escreve a página de um jeito; confira a primeira leitura com seus olhos. A leitura ao vivo ainda não foi testada por nós, só a página salva e as simulações.
