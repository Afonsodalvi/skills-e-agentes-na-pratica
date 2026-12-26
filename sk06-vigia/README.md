# SK.06 · O vigia de preço

Um vigia que lê uma página por dia e só avisa quando a oferta serve.

## Rode

```bash
python3 ingenuo.py pagina-2026-12-25.txt
python3 vigia.py --pagina pagina-2026-12-25.txt
python3 -m pip install pytest
python3 vigia.py --pagina pagina-dois-precos.txt
python3 -m pytest -q test_vigia.py test_edicao.py
python3 -m pytest -q test_alerta.py test_diario.py test_duvida.py test_troca.py
python3 vigia.py
```

## O que esperar

O apressado anuncia o livro por R$ 0,00. O nosso responde "silêncio: versão impressa fora de venda". Na página de treino com dois preços, ele usa o da edição impressa e responde "silêncio: R$ 47,00 com frete, acima do limite". A primeira versão pegava o preço do digital e avisava R$ 17,00. Os testes de `test_edicao.py` nasceram desse erro.

O primeiro comando de testes roda os 17 casos do vídeo. Outras quinze verificações cobrem casos que apareceram na revisão. Três comparam uma suspensão confirmada com uma pergunta e uma informação incerta. Só a declaração de suspensão, isolada junto ao ISBN, reinicia o aviso. Textos diferentes podem deixar a situação em aberto. Confira a loja. Duas conferem que o mesmo aviso não se repete se a loja suspender só a edição digital ou deixar o preço em aberto. Outras três conferem a data e o resultado da última leitura no diário. As sete de test_troca.py cobrem a troca de livro, a volta da oferta, avisos com ressalva e arquivos de estado antigos.

O exercício não exige instalação da skill nem agendamento. Mantenha a agenda desligada no treino. Separe uma pasta, um diário e uma ficha por produto. O programa guarda os avisos por ISBN e mostra no resumo a última leitura válida, com o número do livro. Se o arquivo de estado for de uma versão antiga, sem ISBN, a primeira oferta pode ser anunciada de novo. Faça uma cópia do arquivo antes de trocar de versão. Troque o produto, o ISBN, o endereço, o limite e o frete em `ficha.json`. Antes de agendar, rode uma leitura de verdade e compare com a página aberta. Os testes usam páginas de treino e não garantem a sua loja. Conferiu? Para rodar às 8h, `0 8 * * * cd ~/vigia && python3 vigia.py >> diario.txt`. O programa não manda mensagem. No `diario.txt`, cada linha leva data e hora. Procure com `grep AVISO diario.txt` e olhe a data, porque a oferta pode já ter acabado. Veja também a última leitura, com `tail -2 diario.txt`. Se ela disser "NÃO CONSEGUI VER" vários dias seguidos, o vigia está cego e precisa de ajuste. Falta de aviso, nesse caso, não quer dizer falta de oferta. `test_diario.py` confere isso.

## Quando o preço continua na página

Quando a página ainda mostra um preço, o programa confere também o restante do texto. Só aceita os formatos de treino do arquivo vigia.py. Uma mensagem diferente, mesmo um anúncio ou um título, impede o aviso e mantém a leitura anterior. Isso pode deixar passar uma oferta real. Na consulta ao vivo, a edição impressa estava esgotada. No recorte salvo, simulamos o retorno do livro com uma linha de preço de R$ 25,00. O aviso somou R$ 12,00 de frete e mostrou R$ 37,00. Preço zero exige conferência manual. A página completa da loja pode ter outros textos e impedir o aviso. Se o diário mostrar “NÃO CONSEGUI VER”, abra a loja. Antes de usar o vigia com uma oferta disponível, adapte a leitura e teste a página inteira, inclusive com venda suspensa e preço antigo.

## Cuidado

Use o projeto local sem instalar a skill. Leia o robots.txt e os termos do site antes de agendar. Cada loja escreve a página de um jeito. Confira a primeira leitura com seus olhos. Em 25/12/2026, o programa leu a página ao vivo no Mac e encontrou a edição impressa fora de venda. O site pode mudar. Ele só aceita uma linha no formato "Edição impressa R$ 25,00", com um ISBN na página. Preço riscado, parcelas ou dois livros na mesma página viram "não consegui ver", de propósito. Em outra loja, você vai precisar adaptar a função `ler` e escrever um teste para ela. Para agendar, adapte o caminho do exemplo à pasta e ao Python do seu computador.
