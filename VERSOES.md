# Versões examinadas em 25/12/2026

O comando `npx skills add` baixa a versão mais nova. Se ela mudou, refaça o laudo.

| Skill ou agente | Repositório | Versão | SkillSpector 2.14.0, sem IA |
|---|---|---|---|
| brainstorming | obra/superpowers | `522986d` | 52 de 100, não instalar |
| grill-me e grilling | mattpocock/skills | `688f28b` | 0 e 8 de 100 |
| ui-ux-pro-max | nextlevelbuilder/ui-ux-pro-max-skill | `320c80e` | não terminou em 8 minutos |
| xlsx | anthropics/skills | `719bc4d` | 42 de 100, cautela |
| meeting-action-items | NousResearch/hermes-agent | `1261676` | 0 de 100 |
| product-price-monitor | NousResearch/hermes-agent | `1261676` | 6 de 100 |
| weekly-review-planning | NousResearch/hermes-agent | `1261676` | 7 de 100 |
| backtesting-frameworks | wshobson/agents | `6bd8827` | 0 de 100 |
| quant-analyst | wshobson/agents | `6bd8827` | agente da cena 12, fora do exame da skill |
| research-synthesist | msitarzewski/agency-agents | `20fd2f1` | não examinado, é um arquivo de texto |
| build-dashboard | anthropics/knowledge-work-plugins | `cda82fc` | cautela, exame incompleto |
| redator-adversarial-plus | Afonsodalvi/redator-adversarial-plus | `74dce85` | 100 de 100, não instalar |

## Examinados em 26 e 27/12/2026

| Ferramenta | De quem | Versão | Resultado |
|---|---|---|---|
| rembg, com u2net | danielgatis | `2.0.98` | laudo em `sk11-foto-limpa/laudo.md` |
| CVE MCP Server | mukul975 | `d666bac` | não usamos, laudo em `sk13-fila-de-conserto/laudo.md` |
| ffmpeg-skill | kajisho5 | `5.5.1` | 7 de 100 no SkillSpector, só as instruções. Laudo em `sk14-reel/laudo.md` |
| Chrome DevTools MCP | Google | `1.17.0` | 7 de 100 no SkillSpector, só a skill `chrome-devtools`. Laudo em `sk15-checkup/laudo.md` |
| gdpr-data-handling | wshobson/agents, cópia do pacote `agentic-awesome-skills` 18.8.0 | 27/12/2026 | 27 de 100, cautela. Não usamos, laudo em `sk23-sem-cpf/laudo.md` |
| x-ray | Free Law Project | `0.4.0` | licença BSD de 2 cláusulas, laudo em `sk24-tarja/laudo.md`. Não vai copiada no pacote |
| pdf.js, dentro da página da SK.24 | Mozilla | `6.5.438` | licença Apache 2.0, textos em `licencas/pdfjs-apache-2.0.txt` e `licencas/pdfjs-pecas-de-imagem.txt` |

## Por que usamos uma skill que tirou 100

A redator-adversarial-plus é nossa, e a nota alta merece explicação.

- **Crítico, `scripts/buscar_jurisprudencia.py`, linha 112.** O programa consulta processos pela internet e pode usar uma chave que você define em `DATAJUD_API_KEY`. A lista `HOSTS_PERMITIDOS`, na linha 54, só aceita `api-publica.datajud.cnj.jus.br` e `dadosabertos.web.stj.jus.br`, sempre por https.
- **Alto, `empacotar.sh`, linha 12.** Apaga arquivos temporários da própria pasta criada pelo script.
- **Alto, `tests/test_buscar_jurisprudencia.py`, linha 98.** O endereço `file:///etc/passwd` aparece num teste que confirma o bloqueio dele.

Essa leitura é nossa. Abra as linhas e tire a sua conclusão.

Nota do verificador não é auditoria. Zero apontamento também não é garantia.
