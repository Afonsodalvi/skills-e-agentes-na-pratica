# SK.15 · Nota cem e não cabe no celular

Uma página nossa que tirava nota 100 e não dava para usar no celular. Aqui estão a versão quebrada, a consertada e o pedido que manda o agente medir.

Era a página da SK.04. A de lá já foi trocada pela consertada, e `antes.html` guarda a antiga.

## Veja o erro, sem instalar nada

Extraia o ZIP e abra a pasta `sk15-checkup`.

**Um.** Abra `antes.html` no Chrome do computador. Parece tudo certo.

**Dois.** Aperte F12, ou Option, Command e I no Mac, e clique no ícone de celular, no alto do painel. Escolha 360 de largura.

**Três.** Role até os campos **Tarefa, Dono, Prazo e Página**. Procure também o botão **Apagar**.

**Quatro.** Faça o mesmo com `depois.html`.

## Ligue o Chrome ao agente

Você precisa do Google Chrome, do [Node](https://nodejs.org/) 20.19, 22.12 ou mais novo, e de um agente que aceite MCP. No Claude Code, abra o terminal na pasta do seu projeto:

```bash
claude mcp add chrome-devtools --scope project -- npx -y chrome-devtools-mcp@1.17.0 \
  --isolated --no-usage-statistics --no-performance-crux
```

A barra `\` no fim da linha quer dizer que o comando continua embaixo. No Windows, junte tudo numa linha só, sem a barra. A documentação avisa que lá pode ser preciso pôr `cmd /c` antes do `npx`. A gente ainda não testou lá.

Isso cria um arquivo `.mcp.json` na pasta. O `mcp.json` daqui é uma cópia, para você comparar. Em outro agente, use o mesmo conteúdo na configuração de MCP dele.

Ao abrir o projeto, o Claude Code pergunta se você confia nesse MCP. É esperado. O programa também consulta o npm para saber se há versão nova.

**Os três cuidados.** O `--isolated` abre um navegador vazio, sem as suas senhas, e apaga tudo ao fechar. O `--no-usage-statistics` desliga o envio de dados de uso ao Google. O `--no-performance-crux` impede que o endereço da página vá para a base pública de desempenho do Chrome.

O agente enxerga e controla tudo o que estiver nesse navegador. Não entre no banco, no e-mail nem no painel da loja por ele.

## Faça o pedido

O texto está em `pedido.md`. Troque o nome do arquivo ou o endereço e cole no agente.

## O que a gente mediu

Em 27/12/2026, com o Chrome no modo celular, 360 por 740:

| Medida | Antes | Depois |
|---|---|---|
| Espaço no campo Prazo | 30 px | 264 px |
| Largura que a lista pede | 496 px | 318 px |
| Botões Apagar fora da tela | 5 de 5 | 0 de 5 |
| Nota de acessibilidade | 100 | 100 |
| Nota de boas práticas | 100 | 100 |

Medido no Linux. No Mac, a lista antiga pede 488 px, porque a letra é outra.

**O número que o agente errou.** Na conta dele, o campo Prazo deu 14 px. Quem revisou desconfiou, porque três letras não cabem em 14 px. A margem de dentro tinha sido descontada duas vezes. Peça ao agente a conta, e não só o resultado.

A nota saiu do Lighthouse, que vem junto com a ferramenta. O próprio Lighthouse reclamou da tabela, nas duas versões, e mesmo assim deu 100. Peça ao agente: “rode o lighthouse_audit no modo snapshot, em mobile”.

Repetimos em 320, 430, 600, 740 e 1.280 px. Em 1.280, a imagem de antes e a de depois são idênticas. O programa da página não mudou.

O motor do Safari, num computador, deu 29 e 263 px no campo Prazo. **Não testamos** em aparelho de verdade nem com o teclado do celular aberto. Abra no seu antes de publicar.

## Por que quebrou

A página já tinha uma regra para o celular, com um campo por linha. Mas o formulário trazia um `style` colado nele, com quatro colunas. O que está colado na peça ganha da regra geral. O conserto tirou o `style` dali e, na lista, que não tinha regra nenhuma para o celular, trocou a tabela por cartões.
