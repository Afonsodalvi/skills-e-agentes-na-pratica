# Skills e agentes na prática

Projetos das dez aulas de skills e agentes do curso **Agentes de IA sem Mistério**, de Afonso Dalvi. Cada pasta tem o projeto pronto, os comandos e o que esperar deles.

| Aula | Projeto | Pasta |
|---|---|---|
| SK.01 | **Examine antes de instalar.** Um laudo para decidir se uma skill entra ou não no seu projeto. | [sk01-laudo](sk01-laudo) |
| SK.02 | **Qual embalagem vale mais.** Um comparador de preço por quilo ou litro, antes e depois da skill de interface. | [sk02-comparador](sk02-comparador) |
| SK.03 | **A inflação não se soma.** Uma planilha que corrige um valor pelo IPCA. | [sk03-ipca](sk03-ipca) |
| SK.04 | **Quem ficou de fazer o quê.** Uma tabela de tarefas com dono, prazo e página. | [sk04-ata](sk04-ata) |
| SK.05 | **A estratégia que ganhava demais.** Um teste que tenta derrubar uma regra de câmbio. | [sk05-cambio](sk05-cambio) |
| SK.06 | **O vigia de preço.** Um vigia que lê uma página por dia e só avisa quando a oferta serve. | [sk06-vigia](sk06-vigia) |
| SK.07 | **Seis links, uma prova.** Um dossiê que separa quem mediu de quem repetiu. | [sk07-dossie](sk07-dossie) |
| SK.08 | **A peça apanha aqui dentro.** Uma matriz de revisão e um conferidor de citações. | [sk08-redator](sk08-redator) |
| SK.09 | **Do arquivo público ao painel.** Um painel dos Pix por município do Espírito Santo. | [sk09-painel](sk09-painel) |
| SK.10 | **O agente compensa?.** Um placar para comparar três jeitos de fazer a mesma tarefa. | [sk10-placar](sk10-placar) |

## Como usar

1. Baixe o repositório em **Code → Download ZIP**, ou rode `git clone https://github.com/Afonsodalvi/skills-e-agentes-na-pratica`.
2. Abra `index.html` para entrar nos projetos que funcionam no navegador. Nada do que você digita sai do seu computador.
3. Para os programas, instale o [Python](https://www.python.org/downloads/) 3.10 ou mais novo. Para instalar skills, o [Node.js](https://nodejs.org/).

Os comandos foram rodados em Linux, em 25/12/2026. No Windows, troque `python3` por `python`.

## Antes de instalar qualquer skill

Uma skill pode mandar o assistente ler arquivos e executar programas. Faça o laudo da SK.01 primeiro, inclusive das skills usadas aqui. As versões que examinamos estão em [VERSOES.md](VERSOES.md) e os relatórios em [laudos](laudos).

## Dados e licenças

Os dados são públicos e cada pasta cita a fonte. As skills são de terceiros e não vêm copiadas aqui, com três exceções: o agente Research Synthesist, o conferidor do Redator Adversarial Plus e a biblioteca Chart.js. As licenças estão em [licencas](licencas) e em `sk08-redator/LICENSE`.
