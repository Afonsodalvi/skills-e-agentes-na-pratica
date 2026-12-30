# Laudo · rembg 2.0.98 com u2net

Exame do Claude em 25/12/2026, refeito em 26/12/2026 depois de uma segunda leitura. A versão anterior aprovava dois modelos. O `isnet-general-use` saiu.

| Item | Resultado |
|---|---|
| Origem | github.com/danielgatis/rembg, desde 10/08/2020, versão v2.0.98 de 24/12/2026 |
| Popularidade | 26.394 estrelas, 2.624 cópias, consulta pela API do GitHub em 25/12/2026 |
| Mantenedores | danielgatis com 403 contribuições; o segundo tem 19. Depende muito de uma pessoa |
| Licença do programa | MIT |
| Modelo usado | `u2net.onnx`, 175.997.641 bytes, SHA-256 `8d10d2f3bb75ae3b6d527c77944fc5e7dcd94b29809d47a739a7a728a912b491` |
| Licença do modelo | Apache 2.0 no repositório U-2-Net. O autor escreveu: “All the released codes and models in this repo follow the same license currently” (issue 208) |
| Licença do modelo padrão | bria-rmbg, pede acordo pago para uso comercial, segundo o README. **Não usar em aula nem em loja sem acordo** |
| Custo | Zero, sem conta |
| Rede | Baixa o modelo do GitHub na primeira vez e confere a soma. Depois roda isolado da internet, testado com `unshare -rn` |
| Dados de uso | O onnxruntime 1.32.0 vem com a coleta da Microsoft ligada, segundo o `Privacy.md` dele. O programa desliga com `ORT_DISABLE_TELEMETRY=1`. Não capturamos o envio |
| Envio de fotos | Só se escolher os modelos `withoutbg` ou `atlascloud`, que são serviços pagos na internet. Não usamos |
| Falhas publicadas | Seis avisos no GitHub, dois graves, quase todos no modo servidor (`rembg s`). Corrigidos até a 2.0.91. Não usamos o servidor |
| pip-audit | Um aviso em 26/12/2026, no Pillow 13.0.0, CVE-2026-137940: queda em conta de ImageMath com TIFF forjado. O projeto não usa ImageMath e recusa TIFF pelo nome |
| Máquina | 4 fotos em 8 s, pico de 1,23 GB, dois núcleos, sem placa de vídeo, Python 3.13.18 no Linux |

## A ligação entre o arquivo e a licença

1. O autor do U-2-Net publica os pesos `u2net.pth` no repositório dele, com licença Apache 2.0.
2. Em maio de 2021, na issue 208, perguntaram se a licença valia para os pesos. O autor disse que sim, para código e modelos. Ele também disse que os bancos de fotos têm licenças próprias, que ele não controla, e que o treino usou o DUTS.
3. O README do rembg aponta o repositório do U-2-Net como origem do `u2net.onnx`.

**O que não está provado.** Não comparamos número por número o `u2net.onnx`, convertido pelo rembg, com o `u2net.pth` do autor. Quem afirma essa origem é o README do rembg. A licença das fotos do DUTS não foi examinada. Em outubro de 2026 alguém pediu ao autor uma confirmação específica para uso em site (issue 409). Na cópia da página que lemos, de 21/10/2026, não havia resposta.

## Modelos que ficaram de fora

- **isnet-general-use.** O repositório DIS é Apache 2.0, mas não achamos declaração do autor sobre estes pesos.
- **birefnet-general-lite.** É o de licença mais clara. O autor marca os pesos como MIT, publicou ele mesmo o arquivo ONNX e, em 17/11/2026, respondeu que, na visão dele, o uso comercial é permitido (BiRefNet, issue 331). Mas em 26/12/2026 foi encerrado três vezes por falta de memória, num computador de 7 GB. Não cabe na máquina de muita gente.
- **bria-rmbg.** É o padrão, e pede acordo pago.

## Testado em 26/12/2026

- Instalação do zero com os três comandos do README. Dez testes passaram. Em 27/12/2026 entraram os testes da foto corrompida e da coleta desligada, e são treze.
- No Mac, em 27/12/2026, com o modelo real: as mesmas quatro fotos, sem diferença visível, e a segunda rodada sem internet.
- Quatro fotos CC0. Com a rede desligada, os 16 JPEG, a página e o relatório saíram idênticos, byte a byte.
- Três fotos chamadas `produto.jpg`, `produto.jpeg` e `Produto #2.jpg`: 12 JPEG, seis links distintos, nenhuma imagem quebrada no Chromium, em 360 e 1.280 px.
- A segunda olhada, com margem de 15%, tirou o reflexo da caneca e fechou um buraco da bolsa. Com margens de 5%, 10% e 20%, o reflexo da caneca também sumiu, mas a de 5% manteve o buraco da bolsa.
- Foto noturna de um foguete (SpaceX, CC0, no scikit-image): as duas olhadas falharam.

## Não testado

- Esta versão no macOS. A anterior rodou lá em 25/12/2026.
- Windows.
- Cabelo e pelo em foto de produto.

Decisão: aprovado para a aula, com um modelo só, fixado no código e conferido pela soma.
