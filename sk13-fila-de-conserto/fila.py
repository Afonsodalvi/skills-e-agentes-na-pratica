"""Fila de conserto: quais falhas conhecidas do seu projeto resolver primeiro.

python fila.py package-lock.json          lê um projeto de site (npm)
python fila.py requirements.txt           lê um projeto em Python
python fila.py exemplo/package-lock.json --respostas exemplo   roda sem internet

Lê package-lock.json (npm) e requirements.txt (Python), e consulta três bases públicas. Não instala, não atualiza e não apaga nada.
Pacote sem alerta e sem origem provada também é procurado no registro oficial, para saber se existe.
A regra da casa: consulta que falhou vira NÃO SEI. Nunca vira NÃO.
"""
import argparse, csv, datetime as dt, html, json, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

OSV = 'https://api.osv.dev/v1'
EPSS = 'https://api.first.org/data/v1/epss?cve='
KEV = 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'
PYPI = 'https://pypi.org/pypi/{}/{}/json'
NPM = 'https://registry.npmjs.org/{}/{}'
SIM, NAO, NAO_SEI = 'SIM', 'NÃO', 'NÃO SEI'
ORDEM = {SIM: 0, NAO_SEI: 1, NAO: 2}
# Perguntas de controle: a resposta é conhecida. Se ela não vier, a base não está respondendo direito.
CONTROLE_OSV = ('vite', '5.4.11', 'npm')
CONTROLE_KEV = 'CVE-2021-44228'
REGISTROS = ('https://registry.npmjs.org/', 'https://registry.yarnpkg.com/')
SEM_ORIGEM = 'a lista não prova que é público, então não mandei o nome'
SEM_CHANCE = .10  # sem chance conhecida: vem logo depois das que passam de 10%, e nunca vale zero
GRAU = {'CRITICAL': (4, 'crítica'), 'HIGH': (3, 'alta'), 'MODERATE': (2, 'moderada'), 'MEDIUM': (2, 'moderada'), 'LOW': (1, 'baixa')}


# ---------- 1. Ler a lista de pacotes ----------
def sem_senha(linha):
    """Opções do pip e endereços podem trazer senha. Mostra só o necessário."""
    if re.match(r'(-r|-c|--requirement|--constraint)[ =]', linha) and '://' not in linha:
        return linha  # outro arquivo de lista
    if linha.startswith('-'):
        return linha.split()[0].split('=')[0] + ' (opção do pip)'
    return re.sub(r'://[^@/\s]+@', '://***@', linha).split('?')[0]


def ler_npm(dados, publicos=False):
    achados, provados, fora = set(), set(), []

    def anotar(nome, p):
        versao, origem = str(p.get('version', '')), p.get('resolved')
        pacote = (nome, versao, 'npm')
        if re.match(r'\d', versao) and isinstance(origem, str) and origem.startswith(REGISTROS):
            achados.add(pacote)
            provados.add(pacote)
        elif re.match(r'\d', versao) and not isinstance(origem, str) and publicos:
            achados.add(pacote)
        elif not isinstance(origem, str):
            fora.append(f'{nome} ({SEM_ORIGEM})')
        else:
            fora.append(f'{nome} (não veio do registro público do npm)')

    def antigo(deps):
        for nome, p in deps.items():
            anotar(nome, p)
            antigo(p.get('dependencies', {}))

    if 'packages' in dados:
        for chave, p in dados['packages'].items():
            if 'node_modules/' in chave and not p.get('link'):  # fora de node_modules é código seu
                anotar(p.get('name') or chave.split('node_modules/')[-1], p)
    elif 'lockfileVersion' in dados:
        antigo(dados.get('dependencies', {}))
    else:
        sys.exit('Esse JSON não é um package-lock.json. O package.json não serve, porque só guarda o intervalo de versões.')
    return sorted(achados), sorted(set(fora)), provados


def ler_pacotes(caminho, publicos=False):
    """Devolve (pacotes com versão exata, o que não dá para conferir, pacotes que a lista prova que são públicos).

    Pacote de origem desconhecida pode ser interno. O nome dele só sai do computador com publicos=True."""
    caminho = Path(caminho)
    if not caminho.is_file():
        sys.exit(f'Não encontrei o arquivo {caminho}.')
    if caminho.suffix not in ('.json', '.txt'):
        sys.exit('Ainda não leio esse tipo de arquivo. Use package-lock.json ou requirements.txt.')
    bruto = caminho.read_bytes()
    texto = bruto.decode('utf-16' if bruto[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig')
    if caminho.suffix == '.json':
        try:
            return ler_npm(json.loads(texto), publicos)
        except json.JSONDecodeError:
            sys.exit('O arquivo está cortado ou foi editado à mão. Gere o package-lock.json de novo.')
    achados, fora, outro_endereco = [], [], False
    for linha in texto.splitlines():
        linha = re.split(r'\s#', linha)[0].strip().rstrip('\\').strip()
        if not linha or linha.startswith(('#', '--hash')):
            continue
        m = re.fullmatch(r'([A-Za-z0-9._-]+)\s*(?:\[[^\]]*\])?\s*==\s*([A-Za-z0-9.!+_-]+)\s*(?:;.*|--hash.*)?', linha)
        if m:
            achados.append((nome_pypi(m[1]), m[2], 'PyPI'))
        else:
            fora.append(sem_senha(linha))
            outro_endereco = outro_endereco or usa_outro_endereco(linha)
    if outro_endereco and not publicos:
        return [], fora + [f'{n} ({SEM_ORIGEM})' for n, _, _ in sorted(set(achados))], set()
    return sorted(set(achados)), fora, set()


def usa_outro_endereco(linha):
    """A lista manda buscar pacotes fora do PyPI? Então ela não prova que eles são públicos."""
    m = re.match(r'(?:-i|--index-url|--extra-index-url|-f|--find-links)[ =]*(.+)', linha)
    return bool(m) and not re.match(r'https://pypi\.org/simple/?$', m[1].strip())


def nome_pypi(n):
    return re.sub(r'[-_.]+', '-', n).lower()


# ---------- 2. Perguntar às bases públicas ----------
def buscar(url, corpo=None):
    dados = json.dumps(corpo).encode() if corpo is not None else None
    pedido = urllib.request.Request(url, dados, {'Content-Type': 'application/json', 'User-Agent': 'fila-de-conserto'})
    with urllib.request.urlopen(pedido, timeout=25) as r:
        return json.loads(r.read())


def ordem(v):
    """Chave para comparar versões, com pré-lançamento antes da final e .post depois."""
    m = re.match(r'v?(?:\d+!)?(\d+(?:\.\d+)*)(.*)', str(v).lower())
    if not m:
        return ((0,), 0, ())
    base = [int(x) for x in m[1].split('.')]
    while len(base) > 1 and base[-1] == 0:
        base.pop()
    resto = m[2].split('+')[0].strip('.-_')
    letra = re.match(r'[a-z]*', resto)[0]
    posto = 5 if not resto else 6 if letra in ('post', 'r', 'rev') else {'dev': 0, 'a': 1, 'alpha': 1, 'b': 2, 'beta': 2}.get(letra, 3)
    return (tuple(base), posto, tuple(int(x) for x in re.findall(r'\d+', resto)))


def faixas(ficha, nome):
    """Pares (primeira afetada, correção, última afetada) do pacote."""
    for a in ficha.get('affected', []):
        if nome_pypi(a.get('package', {}).get('name', '')) != nome_pypi(nome):
            continue
        for faixa in a.get('ranges', []):
            if faixa.get('type') == 'GIT':
                continue
            inicio = None
            for e in faixa.get('events', []):
                if 'introduced' in e:
                    inicio = e['introduced']
                elif inicio is not None and ('fixed' in e or 'last_affected' in e):
                    yield inicio, e.get('fixed'), e.get('last_affected')
                    inicio = None
            if inicio is not None:
                yield inicio, None, None


def dentro(versao, faixa):
    ini, corrigida, ultima = faixa
    v = ordem(versao)
    return (ini == '0' or ordem(ini) <= v) and (corrigida is None or v < ordem(corrigida)) and (ultima is None or v <= ordem(ultima))


def correcao(ficha, nome, versao):
    """Versão corrigida informada na faixa em que a instalada está."""
    saidas = [f[1] for f in faixas(ficha, nome) if f[1] and dentro(versao, f)]
    return min(saidas, key=ordem) if saidas else None


def perguntar_osv(pacotes, buscar):
    """Códigos das falhas de cada pacote, com todas as páginas da resposta."""
    achados = {p: [] for p in pacotes}
    pendentes = [(p, None) for p in pacotes]
    while pendentes:
        lote, pendentes = pendentes[:500], pendentes[500:]
        consulta = [{'package': {'name': n, 'ecosystem': e}, 'version': v, **({'page_token': t} if t else {})} for (n, v, e), t in lote]
        resposta = buscar(OSV + '/querybatch', {'queries': consulta})['results']
        if len(resposta) != len(lote):
            raise ValueError('o OSV respondeu menos itens do que a pergunta')
        for (p, _), r in zip(lote, resposta):
            achados[p] += [x['id'] for x in r.get('vulns', []) if x['id'] not in achados[p]]
            if r.get('next_page_token'):
                pendentes.append((p, r['next_page_token']))
    return achados


def escolher_alvo(pacote, fichas, buscar):
    """Menor versão corrigida que não cai em nenhuma falha conhecida. Devolve (versão, conferida)."""
    nome, versao, eco = pacote
    recusadas = set()
    for _ in range(8):
        opcoes = sorted({f[1] for x in fichas for f in faixas(x, nome) if f[1] and ordem(f[1]) > ordem(versao)} - recusadas, key=ordem)
        alvo = next((o for o in opcoes if not any(dentro(o, f) for x in fichas for f in faixas(x, nome))), None)
        if alvo is None:
            return None, False
        try:
            novas = [y for y in (buscar(f'{OSV}/vulns/{i}') for i in perguntar_osv([(nome, alvo, eco)], buscar)[(nome, alvo, eco)]) if not y.get('withdrawn')]
        except Exception:
            return alvo, False
        if not novas:
            return alvo, True
        recusadas.add(alvo)
        fichas = fichas + novas
    return None, False


def consultar_falhas(pacotes, buscar=buscar):
    """Devolve (alertas, alvos). Se o OSV não responder direito, o erro sobe: sem essa lista não existe fila."""
    achados = perguntar_osv(list(dict.fromkeys([*pacotes, CONTROLE_OSV])), buscar)
    if not achados[CONTROLE_OSV]:
        raise ValueError('a pergunta de controle ficou sem resposta')
    alertas, alvos = [], {}
    for pacote in pacotes:
        nome, versao, _ = pacote
        fichas, meus = [], []
        for i in achados[pacote]:
            item = {'pacote': nome, 'versao': versao, 'id': i, 'cves': [], 'grau': None, 'resumo': 'Não consegui ler a ficha.', 'corrigido_em': None, 'ficha_lida': False, 'nomes': {i}}
            try:
                f = buscar(f'{OSV}/vulns/{i}')
                if f.get('withdrawn'):
                    continue
                nomes = {i, *f.get('aliases', []), *f.get('upstream', [])}
                item.update(cves=sorted(x for x in nomes if x.startswith('CVE-')), grau=f.get('database_specific', {}).get('severity'),
                            resumo=f.get('summary') or 'Sem resumo.', corrigido_em=correcao(f, nome, versao), ficha_lida=True, nomes=nomes)
                fichas.append(f)
            except Exception:
                pass
            igual = next((a for a in meus if a['nomes'] & item['nomes']), None)
            if igual is None:
                meus.append(item)
            else:  # a mesma falha com dois códigos conta uma vez
                igual['nomes'] |= item['nomes']
                if i.startswith('MAL-'):
                    igual['id'] = i
                igual['cves'] = sorted({*igual['cves'], *item['cves']})
                igual['ficha_lida'] = igual['ficha_lida'] or item['ficha_lida']
                for c in ('grau', 'corrigido_em'):
                    igual[c] = igual[c] or item[c]
                if igual['resumo'] in ('Sem resumo.', 'Não consegui ler a ficha.'):
                    igual['resumo'] = item['resumo']
        if fichas:
            alvo, conferida = escolher_alvo(pacote, fichas, buscar)
            alvos[f'{nome}@{versao}'] = {'versao': alvo, 'conferida': conferida}
        alertas += [{c: v for c, v in a.items() if c != 'nomes'} for a in meus]
    return alertas, alvos


def conferir_registro(pacotes, buscar=buscar):
    """O OSV responde vazio para pacote limpo e para nome que não existe. Aqui a gente separa os dois.

    Devolve {pacote: motivo} do que não foi confirmado no registro oficial."""
    duvida, falhas = {}, 0
    for pacote in pacotes:
        nome, versao, eco = pacote
        onde, modelo = ('PyPI', PYPI) if eco == 'PyPI' else ('npm', NPM)
        try:
            if falhas >= 3:  # fora do ar: não insiste em cada pacote
                raise OSError
            d = buscar(modelo.format(urllib.parse.quote(nome, safe='@'), urllib.parse.quote(versao, safe='')))
            if nome_pypi((d['info'] if eco == 'PyPI' else d)['name']) != nome_pypi(nome):
                raise ValueError('o registro respondeu sobre outro pacote')
            falhas = 0
        except Exception as erro:
            if getattr(erro, 'code', None) == 404:
                duvida[pacote], falhas = f'não achei no {onde}. Confira o nome e a versão, ou se é pacote interno', 0
            else:
                duvida[pacote], falhas = f'o {onde} não confirmou se existe', falhas + 1
    return duvida


def consultar_chance(cves, buscar=buscar):
    """Chance de ataque nos próximos 30 dias. CVE sem resposta fica de fora, não vira zero."""
    notas = {}
    for i in range(0, len(cves), 50):
        try:
            for x in buscar(EPSS + ','.join(cves[i:i + 50]))['data']:
                if 0 <= float(x['epss']) <= 1:
                    notas[x['cve']] = float(x['epss'])
        except Exception:
            continue
    return notas


def consultar_ataques(buscar=buscar):
    """Lista de falhas com ataque confirmado. Devolve None quando não dá para confiar no que chegou."""
    try:
        d = buscar(KEV)
        itens = {x['cveID']: x.get('dateAdded', '') for x in d['vulnerabilities']}
        if CONTROLE_KEV not in itens or d.get('count') != len(d['vulnerabilities']):
            return None
        return {'versao': d.get('catalogVersion', ''), 'total': len(itens), 'itens': itens}
    except Exception:
        return None


# ---------- 3. Decidir ----------
def situacao(alerta, lista):
    """Já está sendo atacada? SIM, NÃO ou NÃO SEI, com o motivo."""
    if alerta['id'].startswith('MAL-'):
        return SIM, 'pacote marcado como malicioso na base OSV'
    if not alerta['ficha_lida']:
        return NAO_SEI, 'a ficha da falha não abriu'
    if not alerta['cves']:
        return NAO_SEI, 'a falha não tem número CVE, e a lista só usa esse número'
    if lista is None:
        return NAO_SEI, 'a lista de ataques não respondeu'
    for c in alerta['cves']:
        if c in lista['itens']:
            return SIM, f'na lista da CISA desde {data_br(lista["itens"][c])}'
    return NAO, 'fora da lista da CISA nesta consulta'


def data_br(d):
    return '/'.join(reversed(d.split('-'))) if re.fullmatch(r'\d{4}-\d\d-\d\d', d or '') else 'data não informada'


def montar_fila(alertas, notas, lista, alvos=None):
    """Junta por pacote, porque uma atualização costuma resolver vários alertas."""
    grupos = {}
    for a in alertas:
        a['atacada'], a['motivo'] = situacao(a, lista)
        chances = [notas[c] for c in a['cves'] if c in notas]
        a['chance'] = max(chances) if chances else None
        grupos.setdefault((a['pacote'], a['versao']), []).append(a)
    chave = lambda a: (ORDEM[a['atacada']], -(a['chance'] if a['chance'] is not None else SEM_CHANCE), -GRAU.get(a['grau'], (5, ''))[0], a['id'])
    fila = []
    for (nome, versao), itens in grupos.items():
        itens.sort(key=chave)
        alvo = (alvos or {}).get(f'{nome}@{versao}', {'versao': None, 'conferida': False})
        fila.append({'pacote': nome, 'versao': versao, 'alertas': itens, 'atualizar_para': alvo['versao'], 'alvo_conferido': alvo['conferida'],
                     'malicioso': any(a['id'].startswith('MAL-') for a in itens),
                     'salto': bool(alvo['versao']) and ordem(alvo['versao'])[0][0] != ordem(versao)[0][0]})
    return sorted(fila, key=lambda g: (chave(g['alertas'][0]), g['pacote']))


# ---------- 4. Mostrar ----------
def pct(x):
    return NAO_SEI if x is None else ('menos de 1%' if x < .01 else f'{x * 100:.0f}%')


def grau(a):
    return GRAU.get(a['grau'], (0, 'não informada'))[1]


def conselho(g):
    if g['malicioso']:
        return 'Pacote marcado como malicioso. Remova agora, não atualize. Troque as senhas e chaves que estavam nesse computador.'
    if not g['atualizar_para']:
        return 'As fichas não informam uma versão limpa. Leia o aviso do projeto e veja se você usa a parte afetada.'
    t = f'Atualize para {g["atualizar_para"]} ou mais nova.'
    if not g['alvo_conferido']:
        t += ' NÃO SEI se essa versão tem outras falhas. A consulta dela não terminou.'
    if g['salto']:
        t += ' É uma troca grande de versão. Teste numa cópia antes.'
    return t


def quantos(n, um, varios):
    return f'{n} {um if n == 1 else varios}'


def contar(fila):
    todos = [a for g in fila for a in g['alertas']]
    return {'alertas': len(todos), 'pacotes': len(fila), **{s: sum(a['atacada'] == s for a in todos) for s in ORDEM}}


def resultado_vazio(n, fora):
    if not n:
        return 'NÃO SEI. Não consegui conferir nenhum pacote.'
    return 'Nenhuma falha conhecida nos pacotes conferidos, nesta consulta.' + (' O resto ficou sem conferir.' if fora else '')


def texto(fila, n, fora, quando):
    c = contar(fila)
    linhas = [f'Consulta de {quando}. Pacotes conferidos: {n}. Sem conferir: {len(fora)}.', f'Alertas: {c["alertas"]}, em {quantos(c["pacotes"], "pacote", "pacotes")}.',
              f'Já atacadas: SIM {c[SIM]} · NÃO SEI {c[NAO_SEI]} · NÃO {c[NAO]}', '']
    for i, g in enumerate(fila, 1):
        a = g['alertas'][0]
        linhas += [f'{i}. {g["pacote"]} {g["versao"]} · {quantos(len(g["alertas"]), "alerta", "alertas")} · já atacada: {a["atacada"]}', f'   {conselho(g)}']
    if not fila:
        linhas.append(resultado_vazio(n, fora))
    if fora:
        linhas += ['', f'NÃO SEI · não conferi: {", ".join(fora[:20])}' + (f' e mais {len(fora) - 20}. A página traz todos.' if len(fora) > 20 else '')]
    if any(SEM_ORIGEM in x for x in fora):
        linhas.append('Se todos forem públicos, rode de novo com --sao-publicos.')
    return '\n'.join(linhas)


CSS = '''*{box-sizing:border-box}body{margin:0;font:18px/1.5 Inter,system-ui,sans-serif;background:#F4F6F5;color:#112E3A}main{max-width:1040px;width:92%;margin:auto;padding:30px 0 60px}h1{font-size:clamp(1.9rem,4vw,2.7rem);line-height:1.1;letter-spacing:-.025em;margin:0 0 .3em}h2{font-size:1.4rem;margin:0}p{margin:.4em 0;max-width:70ch}.n{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0}.n div{background:#fff;border-radius:14px;padding:14px 20px;flex:1 1 150px}.n b{display:block;font-size:2.2rem;line-height:1.1}.p{background:#fff;border-radius:18px;padding:20px 24px;margin:16px 0}.c{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center}.f{display:inline-block;border-radius:999px;padding:4px 14px;font-weight:750;white-space:nowrap;border:2px solid}.SIM{background:#8F1D14;color:#fff;border-color:#8F1D14}.SEI{background:#FFE08A;color:#3D2C00;border-color:#3D2C00;border-style:dashed}.NAO{background:#fff;color:#33505B;border-color:#8FA3A9}table{border-collapse:collapse;width:100%;font-size:16px}th,td{text-align:left;padding:9px 12px 9px 0;border-top:1px solid #DCE3E1;vertical-align:top}summary{cursor:pointer;font-weight:650;min-height:44px;padding:9px 0}a{color:#0B5B6E}:focus-visible{outline:3px solid #2F6FEB;outline-offset:2px}small{color:#456069}.r{overflow-x:auto}@media(max-width:640px){thead{display:none}tr{display:block;border-top:1px solid #DCE3E1;padding:10px 0}td{display:block;border:0;padding:2px 0}td::before{content:attr(data-t)": ";font-weight:650}}'''


def ficha(s):
    return f'<span class="f {dict(zip(ORDEM, ("SIM", "SEI", "NAO")))[s]}">{s}</span>'


def pagina(fila, n, fora, quando, fontes):
    e, c = html.escape, contar(fila)
    b = f'<h1>Fila de conserto</h1><p>Consulta de {e(quando)}. {quantos(n, "pacote conferido", "pacotes conferidos")}.</p><div class="n"><div><b>{c["alertas"]}</b>alertas</div><div><b>{c["pacotes"]}</b>{"pacote" if c["pacotes"] == 1 else "pacotes"} para mexer</div><div><b>{c[SIM]}</b>já em ataque</div><div><b>{c[NAO_SEI]}</b>não sei</div>' + (f'<div><b>{len(fora)}</b>sem conferir</div>' if fora else '') + '</div>'
    for i, g in enumerate(fila, 1):
        linhas = ''.join(f'<tr><td data-t="Já atacada">{ficha(a["atacada"])}<br><small>{e(a["motivo"])}</small></td><td data-t="Falha"><a href="https://osv.dev/vulnerability/{e(a["id"])}" rel="noreferrer">{e((a["cves"] or [a["id"]])[0])}</a><br>{e(a["resumo"])}</td><td data-t="Gravidade">{grau(a)}</td><td data-t="Chance em 30 dias">{pct(a["chance"])}</td><td data-t="Corrigida em">{e(a["corrigido_em"] or "não informada")}</td></tr>' for a in g['alertas'])
        b += f'<section class="p"><div class="c"><h2>{i}. {e(g["pacote"])} {e(g["versao"])}</h2>{ficha(g["alertas"][0]["atacada"])}<span>{quantos(len(g["alertas"]), "alerta", "alertas")}</span></div><p>{e(conselho(g))}</p><details><summary>Ver os alertas</summary><div class="r"><table><thead><tr><th>Já atacada?</th><th>Falha</th><th>Gravidade</th><th>Chance em 30 dias</th><th>Corrigida em</th></tr></thead>{linhas}</table></div></details></section>'
    if not fila:
        b += f'<section class="p"><h2>{e(resultado_vazio(n, fora))}</h2><p>Falha nova aparece todo dia. Rode de novo.</p></section>'
    if fora:
        b += f'<section class="p"><div class="c"><h2>Não conferidos</h2>{ficha(NAO_SEI)}</div><p>{e(", ".join(fora))}.</p><p>Falta a versão exata, o pacote veio de outro endereço ou não foi confirmado no registro público. Isso não quer dizer que estão seguros.</p></section>'
    b += '<h2 style="margin-top:34px">De onde veio</h2>' + ''.join(f'<p>{e(x)}</p>' for x in fontes)
    b += '<p>NÃO quer dizer fora da lista nesta consulta. Não quer dizer segura. Os resumos das falhas vêm da base, em inglês.</p>'
    return f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fila de conserto</title><style>{CSS}</style></head><body><main>{b}</main></body></html>'


def celula(x):
    """Texto que começa com = + - @ viraria fórmula na planilha."""
    return "'" + x if isinstance(x, str) and x[:1] in tuple('=+-@\t') and x else x


def descrever(alertas, notas, lista, procurados=0, duvida=()):
    cves = {c for a in alertas for c in a['cves']}
    lidas = sum(a['ficha_lida'] for a in alertas)
    registro = [f'Registro oficial de pacotes. Confirmados: {procurados - len(duvida)} de {procurados} sem alerta.'] if procurados else []
    return [f'OSV, falhas por pacote. Fichas lidas: {lidas} de {len(alertas)}.',
            f'EPSS, da FIRST, chance de ataque. Respostas: {len(cves & set(notas))} de {len(cves)} números CVE.',
            f'KEV, da CISA, ataques confirmados. Versão {lista["versao"]}, com {lista["total"]} falhas.' if lista else 'KEV, da CISA. NÃO RESPONDEU. Nenhuma falha foi marcada como NÃO.', *registro]


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('arquivo')
    p.add_argument('--saida', default='saida')
    p.add_argument('--respostas', help='pasta com respostas.json, para rodar sem internet')
    p.add_argument('--sem-lista', action='store_true', help='finge que a lista de ataques não respondeu, para você ver o NÃO SEI')
    p.add_argument('--pular', default='', help='nomes separados por vírgula que não devem sair do computador')
    p.add_argument('--sao-publicos', action='store_true', help='consulta também os pacotes de origem desconhecida. Use só se nenhum for interno')
    a = p.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    pacotes, fora, provados = ler_pacotes(a.arquivo, a.sao_publicos)
    pular = {nome_pypi(x.strip()) for x in a.pular.split(',') if x.strip()}
    fora += [f'{n} (você pediu para pular)' for n, _, _ in pacotes if nome_pypi(n) in pular]
    pacotes = [x for x in pacotes if nome_pypi(x[0]) not in pular]
    if not pacotes and not fora:
        sys.exit('Não encontrei nenhum pacote nesse arquivo.')
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    if a.respostas:
        g = json.loads((Path(a.respostas) / 'respostas.json').read_text(encoding='utf-8'))
        if sorted(map(list, pacotes)) != g['pacotes']:
            sys.exit('As respostas guardadas são de outra lista de pacotes. Rode sem --respostas.')
        quando, alertas, alvos, notas, lista = g['consultado_em'], g['alertas'], g['alvos'], g['chance'], g['ataques']
        guardados = {tuple(x) for x in g.get('confirmados', [])}
    else:
        quando = dt.datetime.now().strftime('%d/%m/%Y às %H:%M')
        if pacotes:
            print(f'Vou mandar {quantos(len(pacotes), "nome", "nomes")} de pacote, com a versão, para bases públicas. Para segurar um nome, use --pular.\n', flush=True)
        try:
            alertas, alvos = consultar_falhas(pacotes) if pacotes else ([], {})
        except Exception as erro:
            aviso = f'NÃO SEI. A base OSV não respondeu direito ({type(erro).__name__}). Isso não quer dizer que está tudo bem. Tente de novo.'
            print(aviso)
            (saida / 'fila.csv').unlink(missing_ok=True)   # resposta velha não fica com cara de nova
            (saida / 'fila.html').write_text(f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>NÃO SEI</title><style>{CSS}</style><main><h1>{html.escape(aviso)}</h1><p>Consulta de {quando}.</p></main></html>', encoding='utf-8')
            return 2
        cves = sorted({c for x in alertas for c in x['cves']})
        notas, lista = consultar_chance(cves), consultar_ataques()
    # Sem alerta e sem origem provada: só conta como conferido se existir no registro oficial.
    com_alerta = {(x['pacote'], x['versao']) for x in alertas}
    procurar = [x for x in pacotes if x[:2] not in com_alerta and x not in provados]
    if a.respostas:
        duvida = {x: 'as respostas guardadas não confirmam se existe' for x in procurar if x not in guardados}
    else:
        duvida = conferir_registro(procurar)
    todos, pacotes = pacotes, [x for x in pacotes if x not in duvida]
    fora += [f'{n} {v} ({motivo})' for (n, v, _), motivo in duvida.items()]
    if a.sem_lista:
        lista = None
    if not a.respostas:
        so_nossas = lista and {**lista, 'itens': {c: d for c, d in lista['itens'].items() if any(c in x['cves'] for x in alertas)}}
        (saida / 'respostas.json').write_text(json.dumps({'consultado_em': quando, 'pacotes': sorted(map(list, todos)), 'confirmados': [list(x) for x in procurar if x not in duvida], 'alertas': alertas, 'alvos': alvos, 'chance': notas, 'ataques': so_nossas}, ensure_ascii=False, indent=1), encoding='utf-8')
    fila = montar_fila(alertas, notas, lista, alvos)
    print(texto(fila, len(pacotes), fora, quando))
    (saida / 'fila.html').write_text(pagina(fila, len(pacotes), fora, quando, descrever(alertas, notas, lista, len(procurar), duvida)), encoding='utf-8')
    with (saida / 'fila.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['ordem', 'pacote', 'instalada', 'atualizar para', 'falha', 'já atacada', 'motivo', 'chance em 30 dias', 'gravidade'])
        for i, g in enumerate(fila, 1):
            for x in g['alertas']:
                w.writerow([celula(v) for v in (i, g['pacote'], g['versao'], g['atualizar_para'] or 'não informada', (x['cves'] or [x['id']])[0], x['atacada'], x['motivo'], pct(x['chance']), grau(x))])
        for x in fora:                    # quem não foi conferido também entra, para a planilha não parecer completa
            w.writerow([celula(v) for v in ('', x, '', '', 'não conferido', NAO_SEI, 'sem resposta não é sem falha', '', '')])
    print(f'\nAbra {saida / "fila.html"} no navegador.')
    return 0 if pacotes else 2


if __name__ == '__main__':
    sys.exit(principal())
