# O que a gente leu e testou

**De onde veio a ideia.** O repositório [wshobson/agents](https://github.com/wshobson/agents), licença MIT, tem uma skill de proteção de dados, a `gdpr-data-handling`. A página mostrava 41,9 mil estrelas numa cópia de 27/10/2026. Lemos uma cópia dela no pacote `agentic-awesome-skills` 18.8.0. Ela orienta programadores a tratar dados de sistemas, seguindo a lei da Europa. O SkillSpector 2.14.0, sem IA, deu 27 de 100, cautela, em 27/12/2026. Não instalamos. Ela não esconde nada sozinha, e o que o aluno precisa é de uma ferramenta. Então fizemos esta página.

## O teste

Claude Code 2.1.358, modelos Haiku e Sonnet, Linux, 27/12/2026. Texto de treino em `exemplo.txt`, com pessoas inventadas. O pedido: quem deve, quanto, o total e uma mensagem de cobrança com o telefone em cima.

| | Texto como estava | Com etiquetas |
|---|---|---|
| Dados pessoais que saem do computador | 13 | **0** |
| Respostas com os seis pontos certos, em 10 rodadas | 10 | 10 |
| Etiqueta inventada ou perdida | não se aplica | 0 |

Os seis pontos: R$ 100,00, R$ 200,00, total de R$ 300,00, os dois telefones e nenhuma etiqueta sobrando depois de devolver. Os treze dados são nome, CPF, telefone, e-mail, CEP e CNPJ. O CNPJ é da loja, não de uma pessoa, mas também sai.

Fizemos esse teste duas vezes, com o mesmo resultado. Os seis pontos não garantem a resposta inteira. Numa das rodadas com etiqueta, a IA errou outra conta, sobre o que sobraria no caixa. Ler a resposta continua sendo trabalho seu.

## A revisão

Outro agente, que não viu a produção, tentou furar a primeira versão. Com o que ele achou, montamos 22 casos em que um dado passava sem etiqueta e sem aviso: número seguido de vírgula, CPF com o traço do Word, nome todo em maiúsculas, dois telefones com barra. Oito textos comuns, como “2019-2022”, eram escondidos por engano. E “Maria Oliveira”, que não estava na lista, virava outra Maria. Consertamos. Nos mesmos casos, agora são 0 de 22 e 0 de 8. Numa segunda leitura, ele achou um erro pior: nome com hífen na lista travava a página em silêncio. Consertamos, e agora qualquer erro aparece escrito, com o aviso para não copiar. O texto do teste com a IA saiu idêntico em todas as versões.

Na revisão no Mac, “placa BRA 2H19” passava em silêncio, e o perfil @fulana também. Agora a placa é escondida depois da palavra “placa”, e fica em laranja sem ela, porque pode ser hora. Perfil e registro de profissão ficam em laranja. Outro leitor comparou a versão nova com a antiga em 249 textos e achou um e-mail com espaço que tinha voltado a passar. Consertamos. São 17 testes.

## O que ela não resolve

**Quem dá para adivinhar.** “O marido da presidente” continua no texto. Não tem nome, e todo mundo da associação sabe quem é.

**Nome que você não listou.** A página não conhece os nomes. Ela mostra em laranja os que parecem nome completo, para você tocar. Nome sozinho, como “falei com a Joana”, e nome em minúscula passam sem aviso.

**Endereço, data de nascimento, foto e áudio.** Não são escondidos.

Trocar por etiqueta não é o mesmo que tornar anônimo. Quem tem a lista desfaz a troca. Isto não é parecer jurídico. Para dado de saúde, de criança ou de cliente da empresa, siga a regra de quem responde por ele.

## Limites do teste

Chromium 159, sem internet, em quatro larguras de tela, no Linux. No Mac, em 27/12/2026, outro revisor rodou a versão anterior no Chrome e no WebKit 27.2, o motor do Safari, em tamanho de computador e de celular, com o mesmo resultado. Não testamos o aplicativo do Safari, o Firefox nem celular de verdade. Todos os dados do exemplo são inventados, porque uma aula sobre esconder dados não pode mostrar os de alguém.
