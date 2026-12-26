# SK.01 · Estrela não é laudo

Um laudo para decidir se uma skill entra ou não no seu projeto.

## Comece pelo laudo

Para o exercício, basta extrair o ZIP e abrir sk01-laudo/laudo.html. Consulte os três relatórios na pasta laudos. Não instale nem execute as skills. A varredura pelo terminal é opcional.

Preencha os cinco campos obrigatórios e escolha uma decisão para essa versão. Ao mudar a skill ou a versão, escolha de novo. Revise também os outros campos antes de baixar o arquivo. Onde vou testar é opcional.

Se quiser repetir as varreduras, confira o nome do projeto NVIDIA SkillSpector nas fontes. Os comandos abaixo usam um ambiente virtual no macOS ou Linux. Use as revisões indicadas. A versão mais recente do repositório pode dar outro resultado.

## Varredura opcional

```bash
python3 -m venv teste
source teste/bin/activate
python3 -m pip install skillspector==2.14.0
skillspector --version
skillspector scan pasta-da-skill --no-llm
```

## O que esperar

Os três relatórios em ../laudos foram produzidos sem modelo. Para repetir, use a pasta brainstorming da revisão 522986d de obra/superpowers e as pastas grill-me e grilling da revisão 688f28b de mattpocock/skills. Substitua pasta-da-skill pelo caminho local de cada uma. O verificador aponta linhas suspeitas. Abra cada uma, escreva o que ela faz e registre a decisão em `laudo.html`. Os relatórios que rodamos estão em `../laudos/`.

## O que ficou fora da nota

Antes de ler a nota, confira a lista de componentes e a cobertura. Com o SkillSpector 2.14.0, uma pasta vazia também recebeu 0/100 e SAFE, mesmo com zero componentes. Na brainstorming, a cobertura foi de 87,5%. Parte do arquivo server.cjs ficou fora do exame. Registre a cobertura junto da nota.

Leia o arquivo inteiro. Em stop-server.sh, a linha 22 remove o arquivo de controle. A linha 114 pode remover a pasta temporária da sessão dentro de /tmp. O relatório não assinalou essa segunda operação.

Dos sete avisos em start-server.sh, cinco apontam comentários nas linhas 109, 125, 130 e 214, esta última duas vezes. As linhas 215 e 217 mostram o servidor em segundo plano. O nono aviso é sobre permissões que a skill não declara.

A análise da brainstorming não inclui a writing-plans. Deixe essa etapa pendente até ler os arquivos da outra skill. Se precisar testar software desconhecido, use um ambiente isolado, sem contas conectadas nem arquivos pessoais. Uma pasta separada só organiza os arquivos.

## Cuidado

A nota não decide sozinha. Zero apontamento não é certificado de segurança.

Fonte do verificador · [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector)
