/* Troca dado pessoal por etiqueta e devolve depois. Roda inteiro no navegador, sem internet. */
const so = s => s.replace(/\D/g, '');
function cpfOk(s) {
  const d = so(s); if (d.length !== 11 || /^(\d)\1+$/.test(d)) return false;
  for (const n of [9, 10]) { let t = 0; for (let i = 0; i < n; i++) t += +d[i] * (n + 1 - i); if ((t * 10 % 11) % 10 !== +d[n]) return false; }
  return true;
}
function luhn(s) {
  const d = so(s); if (d.length < 13 || d.length > 19) return false;
  let t = 0; [...d].reverse().forEach((c, i) => { let x = +c; if (i % 2) { x *= 2; if (x > 9) x -= 9; } t += x; }); return t % 10 === 0;
}
const ano = s => /^(19|20)\d\d\D(19|20)\d\d$/.test(s);
const celular = s => { const d = so(s).replace(/^55(?=\d{11}$)/, '').replace(/^0/, ''); return d.length === 11 && d[2] === '9' && +d.slice(0, 2) > 10; };
// Palavra que anuncia o dado: depois dela, qualquer número daquele tamanho é escondido.
const depois = (palavras, corpo) => new RegExp(`(?<=(?<![\\p{L}])(?:${palavras})(?:\\s*(?:n[ºo°.]*|é|:|-|=))*\\s*)${corpo}`, 'giu');
// Três letras que não são placa: “placa das 7h15”, “SEG 7H30”.
const NAO_PLACA = '(?!(?:d[ao]s|n[ao]s|aos|por|com|foi|era|pra|uma|ate|dia|sai|fim|uti|seg|ter|qua|qui|sex|sab|dom) \\dh\\d\\d)';
// A ordem importa: o mais comprido e específico vem antes.
const TIPOS = [
  ['EMAIL', /[\p{L}\d._%+-]+(?:@ ?| @ )[\p{L}\d-]+(?:\.[\p{L}\d-]+)+/gu],
  ['EMAIL', /[\p{L}\d._%+-]+ ?@ ?(?:[\p{L}\d-]+\.)+(?:com|net|org|gov|edu|br|io|app|co|info|me|pt|dev|ai|tech|site|online|store)(?:\.[a-z]{2})?(?![\p{L}\d])/giu], // com um espaço só, “siga @maria.souza” não é e-mail
  ['PIX', /\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b/gi],
  ['CNPJ', /\b[0-9A-Z]{2}\.?[0-9A-Z]{3}\.?[0-9A-Z]{3}\/[0-9A-Z]{4}-?\d{2}\b/g],
  ['CNPJ', depois('cnpj', '\\d{14}(?!\\d)')],
  ['CARTAO', /(?<![\d.,])\d(?:[ -]?\d){12,18}(?!\d)/g, luhn],
  ['CPF', /(?<!\d)\d{3}\.\s?\d{3}\.\s?\d{3}\s?[-\/]?\s?\d{2}(?!\d)/g],
  ['CPF', /(?<!\d)\d{9}[- ]?\d{2}(?!\d)/g, cpfOk],
  ['CPF', depois('cpf', '\\d{3}[\\d. \\/-]{6,10}\\d{2}(?!\\d)')],
  ['CEP', /(?<![\d.,-])\d{2}\.?\d{3}-\d{3}(?![\d-])/g],
  ['CEP', depois('cep', '\\d{8}(?!\\d)')],
  ['RG', /(?<![\d.,])\d{1,2}\.\d{3}\.\d{3}-[\dXx]\b/g],
  ['RG', depois('rg|identidade', '(?:[A-Z]{2}[- ]?)?\\d[\\d.]{4,11}(?:-[\\dXx])?')],
  ['TELEFONE', /(?<![\d.,])(?:\+?55[ -]?)?\(0?[1-9]\d\)[ -]?9?[ -]?\d{4}[ -]?\d{4}(?!\d)/g],
  ['TELEFONE', /(?<![\d.,])(?:\+?55[ -]?)?0?[1-9]\d[ \/-]9[ -]?\d{4}[ -]?\d{4}(?!\d)/g],
  ['TELEFONE', /(?<![\d.,])(?:\+?55[ -]?)?0?[1-9]\d[ \/-]\d{4}-\d{4}(?!\d)/g],
  ['TELEFONE', /(?<![\d.,])\+?\d{11,14}(?!\d)/g, celular],
  ['TELEFONE', /(?<![\d.,-])9\d{4}[ -]\d{4}(?![\d-])/g],
  ['TELEFONE', depois('tel|telefone|fone|cel|celular|zap|whats|whatsapp|ligue|ligar|ligar para|contato', '\\(?\\d[\\d() -]{6,15}\\d(?!\\d)')],
  ['TELEFONE', /(?<=\uE001 ?(?:\/|ou|e|,) ?)9?\d{4}[ -]\d{4}(?![\d-])/g], // o segundo número, depois de um telefone
  ['PLACA', /(?<![\p{L}\d])[A-Z]{3}-?\d[A-J]\d{2}\b/giu],
  ['PLACA', /(?<![\p{L}\d])[A-Z]{3} \d[A-GIJ]\d{2}\b/gu], // com espaço, só maiúscula e sem H, para não esconder “das 7h15”
  ['PLACA', depois('placa', NAO_PLACA + '[A-Z]{3}[- ]?\\d[A-J\\d]\\d{2}\\b')],
];
// Registro de profissão: CRM 12345, OAB/ES nº 12.345, crea-es 1234.
const REGISTRO = /(?<![\p{L}])(?:CRMV|CRM|CRO|CRP|CRC|CRN|CRF|CRBM|CREA|CREF|CREFITO|CRECI|CRESS|COREN|CAU|OAB)(?![\p{L}])(?:[\s\/.:-]|[A-Z]{2}(?![\p{L}])|n[ºo°]|número|sob o|sob){0,8}\d[\d.]{2,}\d/giu;
const LIGA = new Set(['de', 'da', 'do', 'das', 'dos', 'e']);
const TITULO = 'dona|seu|sr|sra|dr|dra|tia|tio|senhor|senhora|professor|professora|vizinho|vizinha|cliente|aluno|aluna';
const COMUM = 'o|a|e|os|as|já|hoje|ontem|amanhã|então|mas|com|para|pra|de|da|do|que|quando|só|se|avise|avisa|fala|falei|diga|oi|olá|bom|boa|dia|tarde|noite|obrigado|obrigada|cobrar|lembrar|pagou|deve|ligar';
const base = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function moldeNome(nome) { // aceita com e sem acento, e qualquer espaço no meio
  const letra = { a: 'aáàâã', e: 'eéê', i: 'ií', o: 'oóôõ', u: 'uúü', c: 'cç', n: 'nñ' };
  const m = [...base(nome.trim())].map(c => letra[c] ? `[${letra[c]}]` : /\s/.test(c) ? '\\s+' : c.replace(/[.*+?^${}()|[\]\\\/]/g, '\\$&')).join('').replace(/(\\s\+)+/g, '\\s+');
  return new RegExp(`(?<![\\p{L}\\p{N}])${m}(?![\\p{L}\\p{N}])`, 'giu');
}
function esconder(texto, nomes = []) {
  // Traço de Word e PDF vira hífen, e espaço especial vira espaço. Sem isso, o CPF copiado passa batido.
  texto = texto.normalize('NFC').replace(/[\u00A0\u2007\u202F]/g, ' ').replace(/[\u200B-\u200D\uFEFF\u00AD]/g, '').replace(/(?<=[\dA-Z])[\u2010-\u2015\u2212](?=\d)/g, '-');
  const chave = {}, porValor = {}, conta = {}, avisos = [];
  const etiqueta = (tipo, valor, id) => {
    const k = tipo + '|' + id;
    if (!porValor[k]) { conta[tipo] = (conta[tipo] || 0) + 1; porValor[k] = `[${tipo} ${conta[tipo]}]`; chave[porValor[k]] = valor; }
    return porValor[k];
  };
  // Etiquetas viram marcas fora do alfabeto até o fim, para um padrão não mexer no resultado do outro.
  const guardadas = []; let trocas = 0;
  const guarda = e => { trocas++; guardadas.push(e); return `\uE000${String.fromCharCode(0xE100 + guardadas.length - 1)}\uE001`; };
  let t = texto.replace(/[\uE000-\uF8FF]/g, '');
  t = t.replace(/\[(?:EMAIL|PIX|CNPJ|CARTAO|CPF|TELEFONE|CEP|RG|PLACA|PESSOA|NOME) \d+\]/g, x => { avisos.push(`O texto já tinha ${x} escrito. Troque isso antes.`); return x; });
  for (const [tipo, re, vale] of TIPOS) t = t.replace(re, v => (vale && !vale(v)) || (tipo === 'TELEFONE' && ano(v.trim())) ? v : guarda(etiqueta(tipo, v, tipo === 'EMAIL' ? v.toLowerCase() : v.replace(/[^0-9a-z]/gi, '').toLowerCase())));
  const pedidos = [...new Set(nomes.map(n => n.trim().normalize('NFC')).filter(n => n.length > 1))];
  pedidos.forEach((n, i) => { porValor['PESSOA|' + base(n)] ??= `[PESSOA ${i + 1}]`; chave[`[PESSOA ${i + 1}]`] ??= n; }); // o número segue a sua lista
  const lista = [...pedidos].sort((a, b) => b.length - a.length);
  for (const n of lista) t = t.replace(moldeNome(n), () => guarda(etiqueta('PESSOA', n, base(n))));
  // Só o primeiro nome, sozinho: “dona Maria” é a Maria da lista, “Maria Oliveira” não é.
  const donos = {};
  pedidos.forEach(n => { const p = base(n.split(/\s+/)[0]); if (/\s/.test(n) && !/\d/.test(n) && p.length > 2 && !LIGA.has(p)) (donos[p] ??= []).push(n); });
  for (const [p, quem] of Object.entries(donos)) t = t.replace(moldeNome(p), (v, pos, tudo) => {
    if (!/^\p{Lu}/u.test(v)) return v;
    const vemAntes = tudo.slice(0, pos), vemDepois = tudo.slice(pos + v.length);
    if (/^[ \t]+(?:d[aeo]s? )?\p{Lu}/u.test(vemDepois)) return v;
    const a = vemAntes.match(/(\p{Lu}[\p{L}.]*)[ \t]+$/u);
    if (a && !new RegExp(`^(${TITULO}|${COMUM})\\.?$`, 'i').test(a[1])) return v;
    if (quem.length > 1) { avisos.push(`“${v}” pode ser mais de uma pessoa da sua lista. Ganhou uma etiqueta de NOME, só dela.`); return guarda(etiqueta('NOME', v, base(v))); }
    return guarda(etiqueta('PESSOA', quem[0], base(quem[0])));
  });
  const limpo = t.replace(/\uE000([\uE100-\uF8FF])\uE001/g, (_, c) => guardadas[c.charCodeAt(0) - 0xE100]);
  return { texto: limpo, chave, avisos: [...new Set(avisos)], trocas, suspeitos: suspeitos(limpo, pedidos) };
}
function suspeitos(t, pedidos = []) { // o que sobrou e merece um olhar: número comprido e nome próprio
  const s = new Set(), sem = t.replace(/\[[A-Z]+ \d+\]/g, ' · ');
  for (const m of sem.matchAll(/(?<![\d.,]|R\$ ?)\d[\d.\/ -]{3,}\d(?!\d|,\d)/g)) {
    const x = m[0].trim(); // dinheiro, data e período de anos ficam de fora
    if (so(x).length > 5 && !/^\d{1,3}(\.\d{3})+$/.test(x) && !/^\d{1,2}[\/.-]\d{1,2}[\/.-](\d{2}|\d{4})$/.test(x) && !/^\d{4}-\d\d-\d\d$/.test(x) && !ano(x)) s.add(x);
  }
  for (const m of sem.matchAll(/(?<=\p{L}[- ]?)\b\d{1,2}\.\d{3}\.\d{3}\b(?!,\d)/gu)) s.add(m[0]);
  for (const m of sem.matchAll(/(?<![\p{L}\d])(?:[A-Z]{3}[- ]?|[a-z]{3}-?)\d{4}(?![\d.,]*\d)/gu)) if (!/^(ISO|NBR|IEC|JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ|LEI|ART|CEP|ANO|CPF|TEL|DDD|RUA|LTD)/i.test(m[0])) s.add(m[0]);
  const nome = '\\p{Lu}\\p{Ll}+', ini = `(?:${nome}|\\p{Lu}\\.)`;
  for (const m of sem.matchAll(new RegExp(`${nome}(?: (?:d[aeo]s? |e )?${ini})+`, 'gu'))) {
    const x = m[0].replace(new RegExp(`^(${TITULO}) `, 'i'), '').replace(/\.$/, '');
    if (!/^(O|A|Os|As|No|Na|Nos|Nas|Em|Um|Uma) /.test(x)) s.add(x);
  }
  for (const m of sem.matchAll(/(?<![\p{L}])\p{Lu}{3,}(?: (?:D[AEO]S? |E )?\p{Lu}{2,})+(?![\p{L}])/gu)) s.add(m[0]);
  for (const m of sem.matchAll(new RegExp(`(?<=(?<![\\p{L}])(?:${TITULO})\\.? )${nome}`, 'giu'))) if (/^\p{Lu}/u.test(m[0])) s.add(m[0]);
  for (const p of pedidos) for (const x of p.split(/\s+/).slice(1)) if (x.length > 3 && !LIGA.has(base(x)) && ![...s].some(y => base(y).split(' ').includes(base(x)))) for (const m of sem.matchAll(moldeNome(x))) if (/^\p{Lu}/u.test(m[0])) s.add(m[0]);
  for (const m of sem.matchAll(/(?<![\p{L}\d])[A-Z]{3} \dH\d{2}\b/gu)) if (new RegExp('^' + NAO_PLACA, 'i').test(m[0])) s.add(m[0]); // placa com espaço e H: pode ser hora, então só avisa
  for (const m of sem.matchAll(/(?<![\p{L}\d.])@(?!(?:todos|todas|all|media)(?![\p{L}\d_]))[\p{L}\d_.]{2,}[\p{L}\d_]/giu)) s.add(m[0]); // perfil de rede social
  for (const m of sem.matchAll(REGISTRO)) if (!/\D(19|20)\d\d$/.test(m[0])) s.add(m[0]);
  return [...s].filter(x => ![...s].some(y => y.length > x.length && y.includes(x))); // o maior já leva o menor junto
}
function devolver(resposta, chave) {
  const faltou = new Set(), tipos = 'EMAIL|PIX|CNPJ|CARTAO|CARTÃO|CPF|TELEFONE|CEP|RG|PLACA|PESSOA|NOME'; let trocas = 0;
  const troca = (x, tipo, n) => { const k = `[${base(tipo).toUpperCase()} ${n}]`; if (chave[k] === undefined) { faltou.add(k); return x; } trocas++; return chave[k]; };
  const texto = resposta.replace(new RegExp(`[\\[(]\\s*(${tipos})[\\s_-]*(\\d+)\\s*[\\])]`, 'gi'), troca)
    .replace(new RegExp(`(?<![\\p{L}\\[])(${tipos})[ _]?(\\d{1,4})(?![\\d.,\\]-]*\\d)`, 'gu'), troca); // a IA tirou os colchetes
  return { texto, trocas, faltou: [...faltou] };
}
if (typeof module !== 'undefined') module.exports = { esconder, devolver, cpfOk, luhn };
