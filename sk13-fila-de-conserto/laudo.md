# Laudo · CVE MCP Server, de mukul975

Exame de 26/12/2026, na versão `d666bac`, a última do ramo principal, de 22/06/2026.

**Decisão: não usamos como ferramenta da aula.** A ideia é boa e o defeito ensina. Se for usar, siga os cuidados do fim.

| Item | Resultado |
|---|---|
| O que faz | Liga o Claude a consultas públicas de segurança. O README fala em 28 ferramentas |
| Licença | Apache 2.0 no arquivo LICENSE. O README e o pyproject dizem MIT |
| Custo | A consulta básica não pede chave |
| Popularidade | Cerca de 2 mil estrelas, em consulta sem data confirmada |
| Atualização | Seis meses sem mudança no ramo principal. Há correções enviadas por outras pessoas à espera |

## O que a gente testou

**1. A instalação quebra.** Instalamos as peças que o projeto pede. Veio o pacote `mcp` 2.4.1, e o servidor não abriu: `No module named 'mcp.server.fastmcp'`. Com `mcp<2`, veio o 1.30.0, e ele abriu. O defeito está relatado na [issue 18](https://github.com/mukul975/cve-mcp-server/issues/18).

**2. Sem a lista, ele responde que não.** Desligamos a rede e perguntamos por duas falhas que estão na lista da CISA.

```
CVE-2025-31125 is NOT in the CISA KEV catalog.
CVE-2026-140097 is NOT in the CISA KEV catalog.
```

Com um recorte da lista no lugar, a resposta foi `IS in the CISA KEV catalog` para as duas. Só a ferramenta `health_check` mostrou que a lista estava vazia.

**3. Sem a base de falhas, ele diz que não achou nada.** Com a rede desligada, a consulta de três pacotes com alertas conhecidos respondeu `No known vulnerabilities found in 3 scanned packages`. O [pedido de correção 25](https://github.com/mukul975/cve-mcp-server/pull/25), de outra pessoa, relata o mesmo.

**4. A conta de risco troca o que falta por zero.** Chamamos direto a função que calcula a nota, para o CVE-2025-31125.

| Situação | Nota | Conselho |
|---|---|---|
| Tudo respondeu | 76, CRITICAL | PATCH IMMEDIATELY |
| Só a lista de ataques falhou | 36,95, MEDIUM | PATCH WITHIN 72 HOURS |
| Nada respondeu | 0, LOW | SCHEDULE FOR NEXT CYCLE |

**5. Existe outro pacote com o mesmo nome.** No PyPI, `cve-mcp-server` é de outra conta, xishir, desde maio de 2025. Não vimos sinal de má-fé. São dois programas com o mesmo nome. Não instalamos esse pacote.

## Como testamos, e o que ficou de fora

Lemos o código pelas páginas públicas e montamos uma cópia numa máquina separada, sem chave e sem dado pessoal. O fim do arquivo `server.py` não coube na leitura. Por isso a nossa cópia ligou com 22 das 28 ferramentas, com o fim do arquivo reescrito só para abrir o servidor e dois módulos sem uso trocados por marcadores. Dessas, chamamos três: `check_kev`, `scan_dependencies` e `health_check`. A triagem completa, `triage_cve`, e a ferramenta da nota, `calculate_risk_score`, ficaram de fora. A nota veio da função interna.

Não testamos no macOS nem no Windows, nem dentro do aplicativo do Claude. Não lemos linha por linha as consultas de IP, domínio e arquivo suspeito. Exame de versões com falha conhecida nas oito peças principais, com pip-audit: nenhuma em 26/12/2026.

## Se você quiser usar

1. Baixe pelo endereço do GitHub do autor, e não pelo nome no `pip`.
2. Instale com `mcp<2`.
3. Comece cada sessão pelo `health_check`. Se a lista KEV aparecer como `EMPTY`, pare. Ele não testa a base de pacotes. Pergunte antes pelo vite 5.4.11, que tem falha conhecida. Se vier “No known vulnerabilities”, não confie.
4. Não coloque chaves. As consultas básicas funcionam sem elas.
5. Ele grava um registro das perguntas na pasta `.cve-mcp` do seu usuário.
6. Consulte só o que é seu.
