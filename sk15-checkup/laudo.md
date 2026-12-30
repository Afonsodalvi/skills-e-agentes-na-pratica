# Laudo · Chrome DevTools MCP 1.17.0

Exame de 27/12/2026, no Linux.

| Item | Resultado |
|---|---|
| Quem faz | Google, equipe do Chrome DevTools |
| Licença | BSD de 3 cláusulas, arquivo `LICENSE` no pacote |
| Custo | Zero, sem conta e sem chave |
| Popularidade | 64,5 mil estrelas na página do projeto, em cópia de 24/12/2026. Mede popularidade, não qualidade |
| Versão | 1.17.0, de 17/12/2026, no npm |
| Instalação | Com `--ignore-scripts`. Nenhum programa de instalação foi necessário |
| SkillSpector 2.14.0, sem IA | 7 de 100, só a skill `chrome-devtools` |
| Falhas conhecidas | `npm audit` com zero, em 27/12/2026 |
| Dados de uso | **Ligados de fábrica.** O programa tem um endereço do Google para receber estatísticas. `--no-usage-statistics` desliga |
| Desempenho | As ferramentas de velocidade podem mandar o endereço da página à base CrUX. `--no-performance-crux` desliga |
| Versão nova | Consulta o npm ao abrir, para saber se há versão mais nova |
| Arquivos | De fábrica, só grava em pasta permitida. Recusou gravar fora dela no nosso teste |
| O que ele alcança | Tudo o que estiver no navegador ligado a ele, inclusive páginas com a sua conta aberta |

## O que rodou

- Listou as ferramentas e abriu nove páginas deste repositório no modo celular.
- Achou a lista e os campos da SK.04 fora do lugar.
- Rodou a nota do Lighthouse nas nove, e de novo na página consertada: 100 e 100.
- Um agente com ele achou a causa e consertou a página. Uma revisão feita à parte confirmou a lista, os botões e as notas, e corrigiu o espaço do campo Prazo, de 14 para 30 px.

## O que não rodou

- A comparação com um agente sem navegador foi interrompida antes do fim. Por isso a aula não diz que um é melhor que o outro.
- As ferramentas de memória, extensões e gravação de tela.
- O servidor no macOS e no Windows. As medidas da página foram repetidas no Mac, no Chrome e no motor do Safari.
- O modo que se liga ao Chrome que você já usa. Não recomendamos para começar, porque ele enxerga as suas contas abertas.

**Decisão:** aprovado para a aula, com as três opções da instalação.
