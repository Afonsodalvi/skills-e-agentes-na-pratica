# SK.13 · “Não achei” não é “não tem”

Um programa que lê a lista de pacotes do seu projeto e monta uma fila de conserto. Primeiro vem o que já está sendo atacado. O que ninguém conseguiu conferir aparece como **NÃO SEI**.

Abra `exemplo/saida/fila.html` no navegador.

O vídeo mostra um programa de outra pessoa, o CVE MCP Server. A gente testou uma cópia que ligou com 22 das 28 ferramentas. Os detalhes estão em `laudo.md`.

## Rode o exemplo, sem internet

Você precisa do Python 3.12 ou mais novo. Não instala nada além dele. Abra o terminal nesta pasta:

```bash
python3 fila.py exemplo/package-lock.json --respostas exemplo
```

No Windows, use `py` no lugar de `python3`. A gente ainda não testou no Windows.

O exemplo pede dois pacotes de site, em versões antigas escolhidas de propósito. A lista completa tem 64. As respostas guardadas são de 26/12/2026. Foram lidas nas páginas das bases e copiadas para o arquivo `respostas.json`. Rode com internet para ver as de hoje, que podem ser outras.

Agora finja que a lista de ataques não respondeu:

```bash
python3 fila.py exemplo/package-lock.json --respostas exemplo --saida sem-lista --sem-lista
```

Os 21 alertas viram NÃO SEI. Nenhum vira NÃO.

## Rode no seu projeto

Copie para esta pasta a lista de pacotes do seu projeto.

**Site ou programa em JavaScript.** O arquivo é o `package-lock.json`. Ainda não lemos `yarn.lock` nem `pnpm-lock.yaml`.

**Programa em Python.** O arquivo é o `requirements.txt`, com a versão exata, como `pillow==13.0.0`. Ele só mostra o que está escrito nele. Para incluir os pacotes que vêm junto, rode `pip freeze > requirements.txt` no ambiente do projeto.

```bash
python3 fila.py package-lock.json
```

O programa manda os nomes e as versões dos pacotes para a base OSV e os números das falhas para a FIRST. Quando um pacote não tem alerta e a lista não prova de onde ele veio, o nome também vai para o registro oficial, PyPI ou npm. Isso acontece com todo `requirements.txt`. Seu código não sai do computador.

**Pacote interno da empresa.** O `requirements.txt` não diz quais nomes são internos. Se o nome for segredo, peça para pular: `--pular nome1,nome2`. Ele aparece no fim como não conferido.

**Lista que não diz a origem.** Se um pacote do `package-lock.json` vier sem endereço, ou se o `requirements.txt` apontar para outro endereço de pacotes, o programa não manda esses nomes. Eles ficam em NÃO SEI. Se todos forem públicos, rode de novo com `--sao-publicos`.

Ele não instala, não atualiza e não apaga nada. Quem decide é você.

## As três perguntas

CVE é o número de registro público de uma falha, como CVE-2025-31125. A lista de ataques usa esse número. Falha sem CVE não pode ser procurada nela, e por isso fica como NÃO SEI.

**É grave?** A gravidade vem da ficha da falha, na base OSV.

**Tem chance de ser atacada?** O EPSS, da organização FIRST, estima a chance de tentativa de ataque nos próximos 30 dias.

**Já está sendo atacada?** A CISA, agência de segurança dos Estados Unidos, publica a lista KEV, com falhas já usadas em ataque.

## As três respostas

**SIM.** O número da falha está na lista, ou o pacote foi marcado como malicioso. Resolva primeiro.

**NÃO SEI.** A consulta falhou, a ficha não abriu ou a falha não tem número CVE. Pacote sem versão exata, que veio de outro endereço ou que não existe no registro oficial também entra aqui. Olhe antes de decidir.

**NÃO.** Fora da lista nesta consulta. Não quer dizer segura.

A ordem é SIM, NÃO SEI e NÃO. Dentro de cada grupo, a maior chance vem antes. Quem está sem chance conhecida entra logo depois das que passam de 10%. Essa ordem é uma escolha nossa, não é norma.

## Pergunta de controle

Antes de acreditar num “não achei”, o programa pergunta por falhas que a gente sabe que existem. Se a base não reconhece nem essas, a resposta vira NÃO SEI. Faça o mesmo com qualquer ferramenta: pergunte primeiro por algo que você já sabe a resposta.

## Nome que não existe

A base OSV dá a mesma resposta vazia para um pacote limpo e para um nome que ela nunca viu. A primeira versão deste programa caiu nisso. Na revisão de 27/12/2026, um pacote inventado saiu como “Nenhuma falha conhecida”.

Agora, pacote sem alerta só conta como conferido se o nome e a versão existirem no registro oficial, ou se a lista provar que ele veio de lá. Teste você mesmo: escreva `pacote-inventado-teste-sk13==1.0.0` num `requirements.txt` e rode. A resposta tem que ser NÃO SEI.

## O que esperar do exemplo

São 21 alertas em três pacotes. O vite tem 18, e dois já estão na lista de ataques. O esbuild tem um, sem número CVE, e por isso fica como NÃO SEI. O form-data tem dois, um deles crítico, e nenhum na lista.

Pedimos `vite@6.4.6` e `form-data@4.0.6` numa cópia. O esbuild subiu junto, para a 0.25.12, e o `npm audit` foi de 21 alertas para zero, em 26/12/2026. O resumo do `npm audit` conta por pacote, então mostra 3 antes. A lista completa, em `npm audit --json`, traz os 21. Isso conferiu os alertas, não o funcionamento de um site. O vite troca de versão grande, então teste numa cópia antes.

A pasta `exemplo-fotos` traz a lista da nossa aula SK.11. Ela tem um alerta, no Pillow, e a ficha ainda não informava uma versão corrigida naquele dia. A falha fica numa função que o nosso programa não usa.

## Onde ele não ajuda

**Falha nova.** Ele só conhece o que já foi publicado. Rode de novo de tempos em tempos.

**Seu código e sua senha.** Ele lê a lista de pacotes. Não lê o seu programa nem a configuração do servidor, e não sabe se você usa a parte afetada.

**Nome parecido.** Se você digitou errado e o nome errado também existe, ele confere o pacote errado. Leia os nomes da lista.

**Todo ataque do mundo.** A lista da CISA é americana e não traz tudo.

## Rode os testes

```bash
python3 -m pip install pytest
python3 -m pytest -q
```

São 56 testes. Nove deles entregam uma lista de ataques quebrada, vazia ou cortada, e conferem que a resposta é NÃO SEI. Outros usam nome inventado, versão que não existe e registro fora do ar. Todos usam respostas simuladas ou guardadas, sem internet.

## Para usar com um agente

O arquivo `pedido.md` tem o texto pronto. O arquivo `laudo.md` conta o que a gente achou no CVE MCP Server e como ligar esse programa com cuidado, se você quiser.
