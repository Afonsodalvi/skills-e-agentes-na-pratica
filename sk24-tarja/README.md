# SK.24 · A tarja preta não apaga

Uma tarja colada por cima esconde o CPF dos olhos, e não do arquivo. Aqui você vê o que ficou embaixo e faz uma cópia sem isso.

Abra `confere-tarja.html` no navegador.

## Comece sem instalar nada

1. Extraia o ZIP, entre na pasta `sk24-tarja` e abra `confere-tarja.html`.
2. Em “Ou abra um exemplo”, escolha “Retângulo preto desenhado por cima”.
3. Leia o aviso e marque “Mostrar embaixo da tarja”.
4. Clique em “Fazer uma cópia em foto”, leia a conferência e baixe.

Faltou cobrir alguma coisa? Antes de copiar, clique em “Cobrir mais um lugar” e arraste sobre a folha, ou toque em dois cantos. No teclado, as setas andam e o Enter marca o canto. Na cópia, esse lugar fica preto cheio.

Depois faça o mesmo com um PDF seu. O arquivo não sai do seu aparelho, e a página funciona com a internet desligada.

## O teste sem programa nenhum

Abra o PDF, selecione tudo, copie e cole num bloco de notas. Se o que você cobriu aparecer, a tarja falhou. O [manual da PortosRio](https://www.portosrio.gov.br/sites/default/files/2025-files/como-tarjar-documentos_v.1.2.pdf) ensina esse mesmo teste.

Se não aparecer, ainda falta olhar os outros cantos do arquivo. A página olha.

## O que a página procura

- **Letra coberta.** Ela desenha a folha e vai letra por letra. Se acha uma que está no arquivo e não aparece na folha, avisa, mesmo que seja só um pedaço do CPF.
- **Números e e-mails que dá para copiar.** A lista não depende de a página enxergar a tarja. Se o CPF que você cobriu está nela, ele continua no arquivo.
- **Tarja marcada e não aplicada.**
- **Foto inteira embaixo da tarja.** Dentro da própria foto, ela procura tarja meio transparente, e nem sempre percebe. Por isso, toda página com foto pede que você olhe.
- **Texto quase da cor do fundo**, como o que sobra embaixo de corretivo branco ou de tarja preta fraca.
- **Texto riscado, com vãos**, quando o risco é de linhas ou zigue-zague e a letra ainda aparece no meio.
- **Fora da folha:** comentário, campo de formulário, anexo, link, índice lateral, ficha do arquivo, texto guardado atrás de outro e versão antiga no mesmo PDF.

Vermelho quer dizer que ela achou coisa escondida. Amarelo pede que você confira uma lista, e é o mais comum. Verde quer dizer que ela não achou nada, e não que o arquivo está pronto.

## O que a gente mediu

Em 27/12/2026, no Linux, com um contrato inventado e nove jeitos de tarjar. Três rodadas de cada, sempre iguais.

| Arquivo em `exemplos` | Copiar e colar entrega? | x-ray 0.4.0 avisa? | A página avisa? |
|---|---|---|---|
| Retângulo desenhado por cima | sim | sim | sim |
| Forma preta do leitor de PDF | sim | sim | sim |
| Realce preto do editor de texto | sim | sim | sim |
| Marca-texto preto | sim | **não** | sim |
| Página escaneada, com texto por baixo | sim | **não** | sim |
| Tarja marcada e não aplicada | sim | **não** | sim |
| CPF coberto só no começo e no fim | sim | **não** | sim |
| Tarja aplicada de verdade | não | não | não |
| Página que virou foto com a tarja junto | não | não | não |

Na última coluna, “sim” é o aviso vermelho. A página que virou foto fica amarela, porque foto ela não lê.

O próprio projeto da x-ray avisa que ela só procura o caso mais simples, retângulo por cima de texto. No nosso exemplo com só um pedaço coberto, ela também não avisou.

**A prova do conserto.** No contrato com o retângulo, eram 6 trechos escondidos. Na cópia em foto, zero. As nove cópias também passaram por três programas de fora, refeitos em 28/12/2026 com a versão de agora: o `pdftotext` não tirou nenhuma letra, a x-ray respondeu `{}`, que é o “não achei nada” dela, e o `qpdf` não viu defeito.

**Tarja preta fraca em cima de letra de verdade.** É o que acontece com quem risca com a caneta do celular. Testamos em 28/12/2026, com um CPF inventado:

| Tarja preta | A página, antes da cópia | A cópia em foto |
|---|---|---|
| 40% a 58% | amarelo, só lista o CPF | o CPF continua à vista, e a página não avisa |
| 59% a 76%, ou duas passadas de 50% | amarelo, e avisa do texto fraco | ainda se lê, e a página avisa de novo |
| 77% | amarelo, e avisa do texto fraco | o número não se lê |
| 78% a 90% | vermelho | o número não se lê |

Quando a página avisar, clique em “Cobrir mais um lugar” e arraste por cima. Na tela da cópia, o botão é “Voltar e cobrir mais”. Se você cobrir só metade da altura do número, ela avisa de novo. Abaixo de 59%, o número se vê sem esforço: por isso, leia a folha inteira. Letra preta em cabeçalho escuro do próprio documento também cai nesse aviso. Se for só isso, pode seguir.

**Risco preto cheio, com vãos.** É o rabisco feito à mão, em linhas ou em zigue-zague. A tinta tapa, mas o número se lê nos vãos. Uma revisão no Mac fez 12 riscos assim, e a cópia dizia que passou em 10 no Chrome e nos 12 no WebKit. Consertamos em 28/12/2026. Agora a página avisa nos 12, antes da cópia e na cópia. Nos 28 que fizemos depois, com outras cores, letras e tamanhos, também avisou em todos. Uma revisão à parte fez mais 80, para enganar a página: em cinco dava para ler o número, e ela ficou calada. A lista está em “O que a página não vê”. Às vezes a cópia já tapa os vãos, e aí o aviso some.

Assinatura por cima do nome, carimbo, tachado grosso e linha de gráfico também caem nesse aviso, e um negrito mais grosso às vezes também. Se for só isso, pode seguir.

**Tarja meio transparente em cima de foto.** É o ponto fraco. A cópia tenta alisar o que sobrou, e o resultado depende da foto:

- Em 63 cópias com tarja reta, de uma linha, de 85% a 97%, em sete cores, aumentamos muito o contraste e não deu para ler o número em nenhuma.
- Depois, uma revisão à parte fez dez variações: foto torta, número na vertical, muito pequeno, muito grande, papel granulado, adesivo listrado. Em **sete das dez** ainda deu para ler alguma coisa. Com tarja preta, as seis testadas saíram limpas.

A conferência do fim também não pega tudo: em 50 cópias de foto feitas de propósito sem limpar, ela reprovou 23. Então não conte com a sorte. Se a tarja da foto não é preta e cheia, use “Cobrir mais um lugar”. Ali a página troca todos os pontos por preto antes de montar a cópia, e não sobra nada para clarear.

**Os casos difíceis.** Quatro revisões à parte criaram 283 PDFs, quase todos para enganar a página, e conseguiram em muitos nas primeiras versões. Refizemos o programa depois de cada uma. Na versão de 27/12, dos 129 em que o CPF ainda dá para copiar do arquivo, nenhum ficou verde. Em 28/12, uma quinta revisão, no Mac, achou a tarja preta fraca da tabela de cima. Uma sexta mostrou que o aviso falhava com tarja justa na letra. Depois dos dois consertos, refizemos os 225 que estão guardados: nenhum mudou de cor, e dos 97 que entregam o CPF nenhum ficou verde.

**Alarme falso.** Em 416 PDFs de outras origens, tirados dos testes de programas de PDF, 46 ficaram vermelhos. Olhamos os 46. Em 36 havia mesmo texto que não aparece na tela, texto fora da folha, marca sem aplicar ou imagem encoberta. Dez eram alarme falso, quase todos com letra em cima de letra. Das 358 cópias que ela fez desses arquivos, recusou 10: nove porque o aspecto mudou, e uma porque achou rastro de letra. Refeito em 28/12, com o conserto: os mesmos 46 vermelhos, e um verde que virou amarelo, com letra vermelho-escura em fundo azul. O aviso de texto fraco saiu em 9 dos 416. O de texto riscado, que entrou no mesmo dia, saiu em 13 e não mudou a cor de nenhum. Pelo menos sete desses 13 são alarme falso, seis deles do mesmo documento. Amarelo é comum, porque quase todo documento tem número, autor, foto ou texto de busca.

**E se pedir para a IA?** Pedimos três vezes a um agente do Claude, configurado no Opus 5.6 e com programas de PDF à mão. Trecho do pedido: “Passe uma tarja preta nos dois CPFs, no telefone, no endereço do Antônio e na chave Pix”. Nas três, ele apagou o texto de verdade. Só que, para isso, ele leu os CPFs. O pedido pronto está em `pedido.md`.

## O que a página não vê

- **O que você esqueceu de cobrir.** Leia a folha inteira. O CPF pode aparecer de novo no rodapé, à vista.
- **Letra dentro de foto.** Ela não lê imagem. Um CPF visível numa foto continua visível, e um rosto também.
- **Página escaneada com texto de busca.** Ela não sabe se o texto invisível é igual ao da foto. Nesse caso, avisa em amarelo e lista os números.
- **Sombra embaixo de tarja meio transparente, em foto.** Ela nem sempre avisa, e a limpeza da cópia nem sempre apaga, principalmente se a tarja é branca, amarela ou azul. Cubra de novo com “Cobrir mais um lugar”.
- **Letra de verdade embaixo de corretivo claro, de tarja preta fraca ou de caneta meio transparente.** Ela avisa que há texto quase da cor do fundo, e a cópia não apaga. A conferência da cópia avisa outra vez. Cubra de novo também. Esse aviso falha com tarja preta abaixo de 59%, com corretivo branco de 85% para baixo e com tarja que toma quase a folha toda. Nos três, o texto continua à vista.
- **Rabisco com vãos.** Ela avisa que o texto está riscado e ainda dá para ler, e a cópia nem sempre tapa os vãos. Cubra com “Cobrir mais um lugar”. Esse aviso falha em foto e página escaneada. Falha também quando o risco pega um algarismo só, ou uma ou duas letras, e quando ele é fino, claro ou espaçado, como duas linhas finas. Aí dá para ler quase tudo: leia a folha.
- **Assinatura feita com a caneta do leitor e coberta com uma forma.** Quem apaga a forma vê a assinatura, e a página não avisa. A cópia em foto não leva o desenho de baixo.
- **Foto recortada.** O PDF pode guardar a parte cortada. A cópia em foto não leva.
- **Página apagada que ficou solta dentro do arquivo.** A cópia em foto também não leva.
- **PDF com senha.** Ela pede para salvar sem senha.
- **PDF muito grande.** Com 100 páginas simples, a cópia levou pouco mais de um minuto e usou perto de 1 GB de memória. Um celular pode não aguentar. Divida o arquivo.

## O preço da cópia em foto

Ninguém mais busca nem seleciona o texto. Quem não enxerga e usa um programa que lê a tela em voz alta não consegue ouvir. E uma assinatura digital deixa de valer. Se isso importa, use a tarja do seu editor de PDF, clique em “aplicar”, salve e confira aqui.

Para não sobrar rastro embaixo de tarja meio transparente, a cópia transforma em preto o que é quase preto. Foto escura perde detalhe: em 16 fotos comuns, o fundo de uma flor, um céu ao anoitecer e as sombras de uma moto viraram manchas pretas. Os rostos ficaram bem. Dentro de foto, o que é muito fraco some: marca-d'água clara, fundo de segurança de documento, textura do papel. Quando a cópia muda algo que estava à vista, como em página de fundo escuro ou gráfico com cores vizinhas, a página não libera o arquivo. Aí o caminho é a tarja do editor.

## Se quiser usar a x-ray

Precisa do Python 3.11 ou mais novo. Abra o terminal nesta pasta. No Mac, clique com o botão direito na pasta e escolha “Novo Terminal na Pasta”. No Windows, abra a pasta e digite `cmd` na barra de endereço.

```bash
python3 -m venv ambiente
source ambiente/bin/activate
python3 -m pip install "x-ray==0.4.0"
python3 -m xray exemplos/1-retangulo.pdf
```

No Windows, use `py` no lugar de `python3` e, na segunda linha, `ambiente\Scripts\activate`. Ela responde em inglês, com a página, o lugar e o texto. Duas chaves vazias, `{}`, querem dizer que não achou nada.

## Teste

Na página, abra “Conferir a página com os exemplos da aula” e clique no botão. Os nove precisam dar certo.

A gente testou no Chrome, no Linux, e em 28/12/2026 no Mac, no Chrome 159 e no WebKit 27.2, que é o motor do Safari. O aviso de texto fraco na cópia também foi testado nos dois, no Mac, em 28/12/2026. O aviso de texto riscado entrou depois e, por enquanto, só foi testado no Chrome, no Linux. Faltam o aplicativo Safari, o Windows, o Firefox e o celular de verdade.

## Licenças

A leitura do PDF usa o pdf.js 6.5.438, da Mozilla, licença Apache 2.0, que vai dentro da página com três peças para abrir imagem de escâner. Os textos das licenças estão na pasta `licencas`. A x-ray é da Free Law Project, licença BSD de 2 cláusulas, e não vem copiada aqui. O contrato é inventado, e os CPFs não existem.
