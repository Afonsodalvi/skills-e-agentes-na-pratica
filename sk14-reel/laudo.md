# Laudo · ffmpeg-skill 5.5.1

Exame de 27/12/2026, no Linux. No Mac, com o FFmpeg 9.0.2 e sem internet, os três modos saíram com `all 7 checks passed`, e o `corta` cortou o texto do mesmo jeito.

| Item | Resultado |
|---|---|
| Quem faz | kajisho5. São 515 contribuições dele. Fora robôs e o Claude, a pessoa seguinte tem 4 |
| Idade | Repositório de 03/09/2026. No dia do exame, menos de quatro meses |
| Licença | MIT, arquivo `LICENSE` no pacote |
| Custo | Zero, sem conta e sem chave |
| Popularidade | 18.909 estrelas em 27/12/2026, pela API do GitHub |
| SkillSpector 2.14.0, sem IA | 7 de 100, só as instruções |
| Versão | 5.5.1, de 26/12/2026, no npm |
| Instalação | Com `--ignore-scripts`, funcionou. O `setup` copia as instruções para os agentes e cria um comando no sistema |
| Falhas conhecidas | `npm audit` com zero, em 27/12/2026. Ele não examina o programa pronto que vem dentro |
| Rede | Cortou um vídeo com a internet desligada, por `unshare -rn` |
| Endereços no programa | Página do FFmpeg e modelos de transcrição na Hugging Face, só para quem pede |
| Exige | FFmpeg 6.1 ou mais novo. Com o 4.4, recusou |

## Atenção

**Vem um programa pronto.** O pacote traz um executável de 22 MB por sistema. O código está no GitHub, mas a gente não compilou para comparar. Por isso a versão fica fixa em 5.5.1.

**A nota não olha a imagem.** “all 7 checks passed” apareceu em três Reels, inclusive no que cortou o texto da tela. O comando `check` avisa: “not checked: what the picture shows”.

**Aviso falso.** Ele disse que a imagem já tinha legenda. Não tinha. Era a legenda embutida no arquivo.

**É nova demais para a nossa regra.** A gente pede seis meses de vida e mais de uma pessoa ativa. Ela não cumpre nenhuma das duas. O Afonso manteve a aula em 27/12/2026, com este aviso e a versão travada.

## O que não rodou

- A transcrição automática, que baixa 250 MB.
- O corte que segue um rosto em movimento. Com uma foto parada, o corte foi até o rosto.
- Windows e o editor no navegador.

**Decisão:** aprovado para a aula, com a versão fixa e a folha de conferência.
