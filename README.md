# Skills e agentes na prática

Projetos das aulas SK do curso **Agentes de IA sem Mistério**, de Afonso Dalvi. Cada pasta é uma aula e traz o projeto pronto, o passo a passo e o que esperar dele.

## Comece por aqui

1. Clique em **Code → Download ZIP** e extraia a pasta. Se preferir o terminal, rode `git clone https://github.com/Afonsodalvi/skills-e-agentes-na-pratica`.
2. Abra `index.html`. Ele leva aos projetos que funcionam no navegador, sem conta e sem instalar nada.
3. Em cada aula, leia primeiro o `README.md` da pasta.

## Projetos

### Decidir em que confiar

| Aula | Projeto | Onde abre | Pasta |
|---|---|---|---|
| SK.01 | **Estrela não é laudo** · Um laudo para decidir se uma skill entra ou não no seu projeto. | Navegador | [sk01-laudo](sk01-laudo) |
| SK.07 | **Seis links, uma prova** · Um dossiê que separa quem mediu de quem repetiu. | Navegador | [sk07-dossie](sk07-dossie) |
| SK.10 | **O agente compensa?** · Um placar para comparar três jeitos de fazer a mesma tarefa. | Navegador | [sk10-placar](sk10-placar) |

### Cuidar do dinheiro

| Aula | Projeto | Onde abre | Pasta |
|---|---|---|---|
| SK.02 | **Mesma conta, outra tela** · Um comparador de preço por quilo ou litro, antes e depois da skill de interface. | Navegador | [sk02-comparador](sk02-comparador) |
| SK.03 | **A inflação não se soma** · Uma planilha que corrige um valor pelo IPCA. | LibreOffice | [sk03-ipca](sk03-ipca) |
| SK.05 | **Quem espia sempre ganha** · Um teste que tenta derrubar uma regra de câmbio. É simulação, não recomendação. | Navegador, Python opcional | [sk05-cambio](sk05-cambio) |
| SK.06 | **O vigia de preço** · Um vigia que lê uma página por dia e só avisa quando a oferta serve. | Python | [sk06-vigia](sk06-vigia) |

### Trabalhar com documentos e dados

| Aula | Projeto | Onde abre | Pasta |
|---|---|---|---|
| SK.04 | **Quem ficou de fazer o quê** · Uma tabela de tarefas com dono, prazo e página. | Navegador | [sk04-ata](sk04-ata) |
| SK.08 | **A peça apanha aqui dentro** · Uma matriz de revisão e um conferidor de citações. | Navegador e Python | [sk08-redator](sk08-redator) |
| SK.09 | **Do arquivo público ao painel** · Um painel dos Pix por município do Espírito Santo. | Navegador, Python opcional | [sk09-painel](sk09-painel) |

### Resolver problemas com skills

| Aula | Projeto | Onde abre | Pasta |
|---|---|---|---|
| SK.13 | **“Não achei” não é “não tem”** · Uma fila que mostra qual falha de segurança do seu projeto consertar primeiro. | Python 3.12, exemplo no navegador | [sk13-fila-de-conserto](sk13-fila-de-conserto) |

## O que tem em cada lugar

| Lugar | Conteúdo |
|---|---|
| Pastas que começam com `sk` | Um projeto por aula, com `README.md` próprio |
| [`VERSOES.md`](VERSOES.md) | Versão de cada skill que examinamos e a nota que ela recebeu |
| [`laudos`](laudos) | Relatórios completos desses exames |
| [`licencas`](licencas) | Licenças dos materiais de terceiros |
| `requirements.txt` | Pacotes de Python usados nos cálculos e testes. Só `medir.py`, da SK.02, e `testar_painel.py`, da SK.09, pedem também o Playwright e o Chrome |
| `projetos.css` | Aparência das páginas. Mantenha junto das pastas |

## Para rodar os programas

Instale o [Python](https://www.python.org/downloads/) 3.10 ou mais novo. A SK.13 pede o 3.12 e não precisa de nenhum pacote. No Mac ou Linux, dentro da pasta que você extraiu:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

No Windows, crie o ambiente com `python -m venv .venv`, ative com `.venv\Scripts\activate` e troque `python3` por `python`. Os testes foram rodados em Linux, em 26/12/2026.

## Antes de instalar qualquer skill

Os projetos abrem e funcionam sem instalar nenhuma skill. Uma skill pode mandar o assistente ler arquivos e executar programas. Faça o laudo da SK.01 primeiro, inclusive das skills usadas aqui. Nota de verificador não é certificado de segurança.

## Dados e licenças

Os dados são públicos ou de treino, e a origem está na pasta de cada aula. As skills são de terceiros e não vêm copiadas aqui, com três exceções: o agente Research Synthesist, o conferidor do Redator Adversarial Plus e a biblioteca Chart.js. As licenças estão em [licencas](licencas) e em [sk08-redator/LICENSE](sk08-redator/LICENSE).
