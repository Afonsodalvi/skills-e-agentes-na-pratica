# SK.11 · Fundo branco sem estúdio

Um programa que troca o fundo de uma pasta de fotos por branco, no seu computador. Ele olha cada foto duas vezes, inteira e de perto, e você escolhe a que acertou.

Abra `saida/conferir.html` no navegador.

## Instale uma vez

Você precisa do Python 3.12 ou mais novo e de uns 700 MB livres. Abra o terminal nesta pasta. No Mac e no Linux:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

No Windows, troque as duas primeiras linhas por `py -m venv .venv` e `.venv\Scripts\activate`. A gente testou no Linux e no Mac. Falta o Windows.

Sempre que abrir um terminal novo, repita a linha que termina em `activate`.

## Rode

```bash
python foto_limpa.py entrada saida
python -m pytest -q
```

Troque as fotos da pasta `entrada` pelas suas, em JPG, PNG ou WebP. O programa avisa quando encontra foto em HEIC, o formato comum do iPhone, para você salvar como JPG. Na primeira vez, ele baixa o modelo, 176 MB. Depois funciona sem internet.

A biblioteca que roda o modelo, o onnxruntime, manda dados de uso para a Microsoft se ninguém desligar. O programa desliga isso. A documentação dela fala de eventos de uso, e não de fotos.

## O que esperar

Para cada foto saem quatro arquivos. A pasta `inteira` guarda o recorte feito com a foto toda. A pasta `de-perto` guarda o recorte feito só com a região do produto. Em cada uma, `nome.jpg` é quadrada, com fundo branco e 1.200 px, e `nome-confira.jpg` tem fundo rosa.

Rosa dentro do produto é buraco. Coisa estranha em volta é sobra. Escolha a que acertou.

Os nomes de saída ficam simples, só com letras, números e traço. Se duas fotos gerarem o mesmo nome, como `produto.jpg` e `produto.jpeg`, a segunda ganha um número. O arquivo `relatorio.csv` mostra qual foto virou qual arquivo.

**O que dizem os avisos.** “Recorte incerto em 7%” quer dizer que o modelo ficou em dúvida nesse tanto do produto: olhe as bordas. “Encosta na borda da foto” quer dizer que o produto pode estar cortado: refaça a foto com folga em volta. “Produto pequeno, 406 px” quer dizer que há poucos pontos de imagem: chegue mais perto.

Se uma foto estiver corrompida, o programa avisa, pula e segue com as outras. Se você tirar uma foto da pasta `entrada`, os recortes antigos dela continuam em `saida`. Use uma pasta nova quando quiser recomeçar.

Na primeira vez, o programa prepara o modelo e pode passar de um minuto, com a tela parada. Depois, medimos quatro fotos em 8 segundos, com o modelo já baixado, num computador de dois núcleos, sem placa de vídeo, com Python 3.13 no Linux, em 26/12/2026. No Mac, em 27/12/2026, a primeira vez levou 24 segundos, e as seguintes, 3. O programa usou até 1,2 GB de memória.

## Onde ele acerta e onde erra

**Caneca.** Na foto inteira, o reflexo da mesa veio junto. De perto, o reflexo sumiu.

**Bolsa.** De perto, fechou um buraco embaixo. O mato da frente e um galho continuam nas duas.

**Copo.** A estampa da toalha continua dentro do vidro. O programa não avisa sobre isso, você precisa olhar. Como o copo já enche a foto, as duas olhadas saíram iguais.

**Foto noturna.** Fora do vídeo, testamos um foguete fotografado à noite. As duas olhadas falharam, e de perto vieram luzes e uma torre.

Cabelo fino e produto cortado na foto também são difíceis.

## Licença, antes de vender

O programa rembg é livre, com licença MIT. O modelo que ele usa quando você não diz nada, o `bria-rmbg`, pede acordo pago para uso comercial. Por isso este projeto pede sempre o `u2net`.

O repositório do U-2-Net usa a licença Apache 2.0, que permite uso em negócio. O autor respondeu que o código e os modelos publicados seguem [a mesma licença](https://github.com/xuebinqin/U-2-Net/issues/208). Na mesma resposta, ele diz que os bancos de fotos usados no treino têm licenças próprias, que ele não controla. Isso é a nossa leitura, não é parecer jurídico.

O programa confere se o modelo baixado é o mesmo arquivo que a gente examinou. Um teste confirma essa conferência. Nenhum dos dois prova a licença: para isso, abra os links.

Não rode `rembg s`, que abre um servidor, em rede pública. O projeto já corrigiu falhas graves nessa parte.

## Fotos

As quatro são de domínio público, CC0: caneca de Alexandru Stavrică, bolsa de Harsh Jadav e copo de Yesseruser, no Wikimedia Commons, e xícara de Rachel Michetti, no scikit-image.
