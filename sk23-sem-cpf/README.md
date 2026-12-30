# SK.23 · A IA não precisa do CPF

Uma página que troca nome, CPF, telefone e outros dados por etiquetas, antes de você colar o texto na IA. Depois, ela põe os dados de volta na resposta.

Abra `esconder.html` no navegador.

## Use agora

Não instala nada, não pede conta e não usa internet.

1. Extraia o ZIP e abra `esconder.html`, na pasta `sk23-sem-cpf`, com dois cliques.
2. Toque em **Ver um exemplo** para entender.
3. Cole o seu texto e escreva os nomes das pessoas, um por linha.
4. Toque em **Esconder** e leia o resultado. Olhe os itens em laranja: são coisas que parecem nome ou número de alguém.
5. Copie e cole na sua IA, junto com o seu pedido.
6. Traga a resposta para o passo 3 da página e toque em **Pôr os dados de volta**.

Não feche a página no meio. A lista do que é cada etiqueta fica só nela. Se fechar, é só esconder de novo o mesmo texto, com os nomes na mesma ordem, que as etiquetas saem iguais.

## O que ela esconde

CPF, CNPJ, telefone, e-mail, CEP, RG, placa, número de cartão, chave Pix aleatória e os nomes que você listar. O mesmo dado recebe sempre a mesma etiqueta. Assim, a IA sabe que a [PESSOA 1] do começo é a mesma do fim.

Se a lista tem “Maria Aparecida Souza”, a “dona Maria” do texto recebe a mesma etiqueta, e volta com o nome completo. Já “Maria Oliveira” é outra pessoa: fica em laranja, para você decidir. Se houver duas Marias na lista, a Maria sozinha ganha uma etiqueta [NOME 1], e a página avisa.

Perfil de rede social, como @fulana, número de registro de profissão, como CRM, CREA e OAB, e “BRA 2H19” sem a palavra “placa” antes ficam em laranja. Toque neles se forem de alguém. O que você toca em laranja ganha uma etiqueta [PESSOA], mesmo quando é um número. Não é erro, e volta certo no fim.

Número comprido sem formato conhecido também fica em laranja. Pode ser um pedido ou uma conta. Só você sabe.

Valor em reais, data e hora ficam, porque a IA precisa deles para trabalhar.

## Quando usar

Lista de cobrança, reclamação de cliente, conversa de grupo, ficha de inscrição, e-mail do condomínio, currículo que você vai resumir.

## O que ela não esconde

“O marido da presidente” não tem nome, e todo mundo sabe quem é. Nome sozinho que não está na lista, como “a Joana”, passa sem aviso. Endereço, data de nascimento, foto e áudio também passam. Leia antes de copiar. Se a frase aponta para alguém, mude a frase.

Trocar por etiqueta não torna o texto anônimo. Para dado de saúde, de criança ou de cliente da empresa, siga a regra de quem responde por ele.

## Se a IA mexer nas etiquetas

A página entende `[pessoa 1]`, `(PESSOA 1)`, `[PESSOA_1]` e até `PESSOA 1` sem colchetes. Se aparecer uma etiqueta que não existe, ela avisa: a IA pode ter inventado. Volte e confira a frase.

## Desafio

Pegue uma mensagem sua, dessas que você já colou numa IA. Conte quantos dados de outras pessoas estavam lá. Esconda, peça de novo e compare as respostas.

## Para quem programa

O motor está em `motor.js`. Com o Node 20 ou mais novo, `node --test teste.js` roda os testes. Para mudar a página, edite `molde.html` e rode `python3 montar.py`. O arquivo `laudo.md` conta o teste com a IA e os limites.
