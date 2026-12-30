# SK.14 · Sete de sete e o texto cortado

Um programa que corta um Reel pela frase, em volta da ffmpeg-skill. Ele acha o trecho na legenda, quebra a legenda comprida e monta uma folha com todas elas, para você olhar antes de postar.

A skill é nova: nasceu em 03/09/2026, e quase tudo foi feito por uma pessoa só. Por isso a versão fica travada em 5.5.1.

## Antes

Extraia o ZIP. Abra a pasta `sk14-reel` e, dentro dela, o terminal. No Mac, clique na pasta com o botão direito e escolha Novo Terminal na Pasta. No Windows, clique com o botão direito dentro da pasta e escolha Abrir no Terminal.

Você precisa de Python 3.10, [Node 18](https://nodejs.org/) e [FFmpeg 6.1](https://ffmpeg.org/download.html), ou mais novos. Confira:

```bash
npx -y ffmpeg-skill@5.5.1 doctor
```

A resposta boa começa com `ready`. A linha `speech: no model yet` não atrapalha, porque a gente usa a legenda pronta.

A primeira vez baixa a skill do npm. Depois, o corte roda no seu computador.

## Corte o seu vídeo

Copie para a pasta `sk14-reel` o vídeo e a legenda dele, em SRT. SRT é um arquivo de texto com a fala e a hora de cada legenda. Ela vem do YouTube, do seu editor ou de um programa de transcrição.

```bash
python3 reel.py aula.mp4 legendas.srt "primeira frase" "última frase" reel.mp4
```

No Windows, use `py` no lugar de `python3`. A gente rodou com a skill de verdade no Linux e no Mac. Falta o Windows.

As frases não precisam de acento nem de pontuação. Se uma delas aparecer mais de uma vez, o programa para e avisa. Copie um pedaço maior.

Saem três arquivos: o Reel, a legenda usada e a **folha**. O vídeo original não muda. Se um dos três já existir, o programa para, para não apagar a legenda que você corrigiu.

Ele também para se a legenda for mais comprida que o vídeo. É sinal de que ela veio de outra versão.

## Escolha o jeito de ficar em pé

```bash
python3 reel.py aula.mp4 legendas.srt "..." "..." reel.mp4 --modo barras
```

`desfocado` é o padrão e mostra a tela inteira. Bom para texto. `barras` faz o mesmo com faixas pretas. `corta` enche a tela e perde os lados. Bom para uma pessoa falando.

Para ver o comando sem fazer nada, ponha `--simular` no fim.

## Abra a folha

Abra o arquivo que termina em `-folha.jpg`. Cada quadro é uma legenda. Procure texto cortado, legenda em cima de texto e letra que não se lê no celular. Depois assista uma vez com som.

## Peça ao agente

Para o agente conhecer a skill, instale uma vez:

```bash
npx -y ffmpeg-skill@5.5.1 setup
```

Isso copia as instruções para a pasta de skills dos agentes que ele encontrar e cria o comando `ffmpeg-skill`. Se faltar o FFmpeg, ele pode instalar também. Depois peça:

> Use o reel.py desta pasta. Quero um Reel do arquivo [vídeo], de "[primeira frase]" até "[última frase]", com a legenda [arquivo]. Mostre a folha com todas as legendas antes de dizer que está pronto.

## O que a gente mediu

Em 27/12/2026, no Linux, com uma aula nossa narrada por voz robótica de teste. Dois agentes do Claude, configurados no Opus 5.6, receberam o mesmo pedido. Foram três rodadas de cada:

| Medida | Com a skill | Só o FFmpeg |
|---|---|---|
| Letras do último comando que gerou o vídeo | 168, 151 e 176 | sem registro completo, 716 e 727 |
| Vezes que gerou o vídeo | 2, 1 e 2 | 2, 2 e 2 |
| Tempo | 2 min 04 s, 1 min 46 s e 3 min 02 s | 2 min 22 s, 2 min 35 s e 2 min 49 s |
| Volume | -14,4 LUFS nas três | -14,1, -14,0 e -14,1 LUFS |
| Trecho importante ampliado | não, nas três | sim, nas três |

As letras contam só o comando, com os espaços. Arquivo à parte ficou de fora dos dois lados: com a skill, o agente refez a legenda uma vez. Sem ela, usou um arquivo de legenda ou de filtro nas três. Na primeira rodada sem a skill, o filtro estava num desses arquivos, que a gente não guardou. Por isso ela não tem número.

Com a skill, nas duas vezes em que a legenda original foi usada, 2 das 11 legendas saíram em três linhas. Com o `reel.py`, no mesmo trecho, foram 0 de 14.

Sem a skill, o agente remontou a tela e ampliou o trecho importante. Na nossa opinião, ficou melhor. No tempo, deu quase empate. As rodadas correram ao mesmo tempo no mesmo computador, então leia os tempos como ordem de grandeza.

## Teste

```bash
python3 -m unittest -v
```

São vinte e um testes, sem instalar nada.
