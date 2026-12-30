# Laudo · x-ray 0.4.0 · 27/12/2026

Procura tarja malfeita em PDF: retângulo preto com texto por baixo.

| Item | O que a gente viu |
|---|---|
| Quem faz | Free Law Project, organização sem fins lucrativos dos Estados Unidos, que reúne documentos da justiça de lá |
| Licença | BSD de 2 cláusulas. Ela usa o PyMuPDF, de licença AGPL. Para usar no seu computador, não muda nada. Para embutir num produto, leia antes |
| Custo | zero, sem conta e sem chave |
| Versão | 0.4.0, de 14/10/2026. São 16 versões desde setembro de 2021 |
| Falhas conhecidas | nenhuma em 12 pacotes, no `pip-audit` de 27/12/2026 |
| Rede | só baixa se você passar um endereço que começa com `https://`. Com a internet desligada, funcionou |
| Tamanho | 450 linhas de Python. A gente leu o começo e os pontos que usam a rede, e não o programa inteiro |

**O que ela acha.** Retângulo desenhado, forma preta do leitor de PDF e realce preto do editor de texto.

**O que ela não acha.** Marca-texto preto, página escaneada com texto por baixo, tarja marcada que falta aplicar e CPF coberto só no começo e no fim. O site do projeto avisa que ela só cobre o caso mais básico.

**Não testado com a x-ray:** Mac, Windows e PDF de verdade com dado de alguém. Popularidade não foi conferida.

## A página da aula

Feita pela gente. Ela segue a lista de ordens que desenha a folha, descobre onde cada letra foi posta e compara com o que aparece. Se a letra está no arquivo e não aparece, ela avisa. O leitor é o pdf.js 6.5.438, da Mozilla.

| Item | O que a gente viu |
|---|---|
| Rede | a página proíbe pedido de rede, e no teste não houve nenhum |
| Duas primeiras versões | reprovadas por revisões à parte: davam sinal verde para CPF coberto pela metade, tarja com rótulo, letra quase preta no preto e foto com tarja meio transparente |
| Terceira e quarta revisões | acharam tarja clara em foto que ainda se lia depois da cópia, e formatos de número fora da lista. A lista foi consertada, o texto parou de prometer, e entrou o botão “Cobrir mais um lugar” |
| Quinta revisão, no Mac, 28/12/2026 | Chrome 159 e WebKit 27.2, o motor do Safari: os nove exemplos deram certo. Achou tarja preta de 60% a 75% em cima de letra de verdade: a cópia dizia que passou, e o CPF ainda se lia |
| Sexta revisão, 28/12/2026 | o aviso novo falhava com tarja justa na letra e quando a pessoa cobria só metade da altura do número. Consertado |
| Reconferência no Mac, 28/12/2026 | o aviso de texto fraco, antes e na cópia, deu certo no Chrome 159 e no WebKit 27.2. Achou rabisco preto cheio, com vãos: a cópia dizia que passou, e o número ainda se lia |
| Sétima revisão, 28/12/2026 | aprovou o aviso de texto riscado, com ajustes. Achou que ele se calava quando só os dois últimos algarismos do CPF estavam riscados. Consertado. Com risco fino, claro ou espaçado, ele continua calado |
| Versão de agora | avisa também do texto riscado, antes da cópia e na cópia. Esse aviso novo só foi testado no Chrome, no Linux, em 28/12/2026. Os números estão no `README.md` |
| Não testado | o aplicativo Safari, o Windows, o Firefox e o celular de verdade |
| O que ela não garante | que não sobrou nada à vista. Quem sabe o que precisava cobrir é você |
