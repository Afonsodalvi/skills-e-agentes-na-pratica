import json
import urllib.error
from pathlib import Path
import pytest
import fila as F

AQUI = Path(__file__).parent
FALHAS, CONFERIR = F.consultar_falhas, F.conferir_registro
ALVOS = {'vite@5.4.11': {'versao': '6.4.6', 'conferida': True}}
LISTA = {'versao': 'x', 'total': 1, 'itens': {'CVE-2025-31125': '2026-01-22'}}


def alerta(cve='CVE-2025-31125', pacote='vite', grau='MODERATE', para='5.4.16', lida=True, versao='5.4.11'):
    return {'pacote': pacote, 'versao': versao, 'id': f'GHSA-{pacote}-{cve}', 'cves': [cve] if cve else [], 'grau': grau, 'resumo': 'r', 'corrigido_em': para, 'ficha_lida': lida}


def test_atacada_moderada_passa_na_frente_da_critica():
    fila = F.montar_fila([alerta('CVE-2025-7783', 'form-data', 'CRITICAL', '4.0.4'), alerta()], {'CVE-2025-7783': .9, 'CVE-2025-31125': .01}, LISTA)
    assert [g['pacote'] for g in fila] == ['vite', 'form-data']


@pytest.mark.parametrize('resposta', [OSError('fora do ar'), {}, {'vulnerabilities': []}, {'vulnerabilities': [], 'count': 0}, {'vulnerabilities': [{'cveID': 'CVE-1'}], 'count': 1867}, {'vulnerabilities': [{}], 'count': 1}, {'vulnerabilities': [{'cveID': 'CVE-1'}], 'count': 1}, None, 'texto'])
def test_lista_que_falha_nunca_vira_nao(resposta):
    def buscar(url, corpo=None):
        if isinstance(resposta, Exception):
            raise resposta
        return resposta
    lista = F.consultar_ataques(buscar)
    assert lista is None
    assert F.situacao(alerta(), lista)[0] == F.NAO_SEI


def test_lista_inteira_e_aceita():
    lista = F.consultar_ataques(lambda u, c=None: {'catalogVersion': 'v', 'count': 2, 'vulnerabilities': [{'cveID': 'CVE-2025-31125', 'dateAdded': '2026-01-22'}, {'cveID': F.CONTROLE_KEV}]})
    assert F.situacao(alerta(), lista) == (F.SIM, 'na lista da CISA desde 22/01/2026')
    assert F.situacao(alerta('CVE-2025-7783'), lista)[0] == F.NAO


def test_sem_cve_ou_sem_ficha_e_nao_sei():
    assert F.situacao(alerta(None), LISTA)[0] == F.NAO_SEI
    assert F.situacao(alerta(lida=False), LISTA)[0] == F.NAO_SEI


def test_chance_que_falta_nao_vira_zero():
    notas = F.consultar_chance(['CVE-1', 'CVE-2'], lambda u, c=None: {'data': [{'cve': 'CVE-1', 'epss': '0.5'}]})
    assert notas == {'CVE-1': .5}
    g = F.montar_fila([alerta('CVE-2')], notas, LISTA)[0]
    assert g['alertas'][0]['chance'] is None and F.pct(None) == F.NAO_SEI
    assert F.consultar_chance(['CVE-1'], lambda u, c=None: 1 / 0) == {}
    assert F.consultar_chance(['CVE-1'], lambda u, c=None: {'data': [{'cve': 'CVE-1', 'epss': 'nan'}, {'cve': 'CVE-2', 'epss': '7.5'}]}) == {}


def test_osv_fora_do_ar_para_com_erro(monkeypatch, tmp_path, capsys):
    def cai(*a, **k):
        raise OSError
    monkeypatch.setattr(F.urllib.request, 'urlopen', cai)
    assert F.principal([str(AQUI / 'exemplo/package-lock.json'), '--saida', str(tmp_path / 's')]) == 2
    assert 'NÃO SEI' in capsys.readouterr().out
    assert 'NÃO SEI' in (tmp_path / 's/fila.html').read_text(encoding='utf-8')


def base(fichas, versoes, controle=True):
    """OSV de mentira: fichas por código e códigos por (pacote, versão)."""
    def buscar(url, corpo=None):
        if url.endswith('querybatch'):
            saida = []
            for q in corpo['queries']:
                p = (q['package']['name'], q['version'])
                if p == F.CONTROLE_OSV[:2] and p not in versoes:
                    saida.append({'vulns': [{'id': 'CONTROLE'}]} if controle else {})
                elif 'page_token' in q:
                    saida.append({'vulns': [{'id': x} for x in versoes[p][1:]]})
                else:
                    ids = versoes.get(p, [])
                    saida.append({'vulns': [{'id': x} for x in ids[:1]], **({'next_page_token': 't'} if len(ids) > 1 else {})})
            return {'results': saida}
        f = fichas[url.rsplit('/', 1)[1]]
        if isinstance(f, Exception):
            raise f
        return f
    return buscar


def fic(nome, *faixas, **mais):
    return {'summary': 's', 'database_specific': {'severity': 'HIGH'}, 'affected': [{'package': {'name': nome}, 'ranges': [{'type': 'SEMVER', 'events': list(f)}]} for f in faixas], **mais}


def de(a, b):
    return [{'introduced': a}, {'fixed': b}]


def test_osv_com_pagina_ficha_quebrada_e_retirada():
    b = base({'A': fic('nuxt', de('6.0.0', '6.0.9'), de('5.0.0', '5.4.16'), aliases=['CVE-9']), 'B': OSError(), 'C': {'withdrawn': '2026-01-01'}}, {('nuxt', '5.4.11'): ['A', 'B', 'C']})
    a, alvos = F.consultar_falhas([('nuxt', '5.4.11', 'npm')], b)
    assert [x['id'] for x in a] == ['A', 'B']
    assert a[0]['corrigido_em'] == '5.4.16' and a[0]['cves'] == ['CVE-9'] and a[1]['ficha_lida'] is False
    assert alvos == {'nuxt@5.4.11': {'versao': '5.4.16', 'conferida': True}}


def test_base_que_nao_reconhece_a_pergunta_de_controle():
    with pytest.raises(ValueError):
        F.consultar_falhas([('nuxt', '1.0.0', 'npm')], base({}, {}, controle=False))


def test_nao_recomenda_versao_que_ainda_tem_falha():
    fichas = {'A': fic('nuxt', de('3.0.0', '3.9.0'), de('4.0.0', '4.6.4')), 'B': fic('nuxt', de('0', '4.6.0')), 'C': fic('nuxt', de('4.6.0', '4.7.0'))}
    alvos = F.consultar_falhas([('nuxt', '3.8.0', 'npm')], base(fichas, {('nuxt', '3.8.0'): ['A', 'B'], ('nuxt', '4.6.4'): ['C']}))[1]
    assert alvos['nuxt@3.8.0'] == {'versao': '4.7.0', 'conferida': True}


def test_mesma_falha_com_dois_codigos_conta_uma():
    b = base({'GHSA-1': fic('jinja2', de('0', '3.0'), aliases=['CVE-1']), 'PYSEC-1': fic('jinja2', de('0', '3.0'), aliases=['CVE-1', 'GHSA-1'])}, {('jinja2', '2.10'): ['GHSA-1', 'PYSEC-1']})
    assert len(F.consultar_falhas([('jinja2', '2.10', 'PyPI')], b)[0]) == 1


def test_pacote_malicioso_manda_remover():
    g = F.montar_fila([{**alerta(None, 'ruim', para=None), 'id': 'MAL-2026-1'}], {}, None)[0]
    assert g['alertas'][0]['atacada'] == F.SIM and 'Remova agora' in F.conselho(g)


@pytest.mark.parametrize('menor,maior', [('5.0rc1', '5.0'), ('1.0.post1', '1.0.1'), ('1.0', '1.0.post1'), ('4.2a1', '4.2'), ('6.4.6', '6.4.10'), ('1.0.dev1', '1.0a1'), ('7.0.0-beta.1', '7.0.0-beta.2')])
def test_ordem_das_versoes(menor, maior):
    assert F.ordem(menor) < F.ordem(maior)


def test_nome_com_ponto_e_ultima_afetada():
    f = fic('jaraco.context', de('5.2.0', '6.1.0'))
    assert F.correcao(f, 'jaraco-context', '5.3.0') == '6.1.0'
    g = fic('pillow', [{'introduced': '0'}, {'last_affected': '13.0.0'}])
    assert F.correcao(g, 'pillow', '13.0.0') is None and [F.dentro(v, x) for x in F.faixas(g, 'pillow') for v in ('13.0.0', '13.0.1')] == [True, False]


def test_osv_que_responde_menos_do_que_a_pergunta():
    with pytest.raises(ValueError):
        F.consultar_falhas([('vite', '5.4.11', 'npm')], lambda u, c=None: {'results': []})


def test_requirements_separa_o_que_nao_da_para_conferir(tmp_path):
    f = tmp_path / 'requirements.txt'
    f.write_text('# nota\nrembg[cpu]==2.0.98\nPillow == 13.0.0  # foto\npytest\nnumpy>=2\n-r outro.txt\nflask==3.0 ; python_version > "3"\n')
    certos, fora, _ = F.ler_pacotes(f)
    assert certos == [('flask', '3.0', 'PyPI'), ('pillow', '13.0.0', 'PyPI'), ('rembg', '2.0.98', 'PyPI')]
    assert fora == ['pytest', 'numpy>=2', '-r outro.txt']


def test_uma_atualizacao_por_pacote_e_aviso_de_salto():
    g = F.montar_fila([alerta(), alerta('CVE-2', para='6.4.6'), alerta('CVE-3', para=None)], {}, LISTA, ALVOS)
    assert len(g) == 1 and g[0]['atualizar_para'] == '6.4.6' and g[0]['salto']
    assert 'NÃO SEI' in F.conselho({**g[0], 'alvo_conferido': False}) and 'NÃO SEI' not in F.conselho(g[0])


def test_lista_sem_nada_conferivel_nao_vira_tudo_bem(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(F, 'consultar_ataques', lambda: None)
    f = tmp_path / 'requirements.txt'
    f.write_text('flask\nrequests>=2\n')
    assert F.principal([str(f), '--saida', str(tmp_path / 's')]) == 2
    for t in (capsys.readouterr().out, (tmp_path / 's/fila.html').read_text(encoding='utf-8')):
        assert 'NÃO SEI. Não consegui conferir nenhum pacote.' in t and 'Nenhuma falha conhecida' not in t


def test_npm_separa_o_que_nao_veio_do_registro(tmp_path):
    f = tmp_path / 'package-lock.json'
    reg = 'https://registry.npmjs.org/x.tgz'
    f.write_text(json.dumps({'lockfileVersion': 3, 'packages': {'': {}, 'apps/loja': {'name': 'loja', 'version': '1.0.0'}, 'node_modules/loja': {'link': True, 'resolved': 'apps/loja'},
                 'node_modules/bom': {'version': '1.0.0', 'resolved': reg}, 'node_modules/fork': {'version': '1.0.0', 'resolved': 'git+ssh://git@github.com/a/b.git#1'}, 'node_modules/local': {'version': '1.0.0', 'resolved': 'file:x.tgz'}}}))
    certos, fora, _ = F.ler_pacotes(f)
    assert certos == [('bom', '1.0.0', 'npm')] and [x.split()[0] for x in fora] == ['fork', 'local']
    f.write_text(json.dumps({'lockfileVersion': 1, 'dependencies': {'a': {'version': '1.0.0', 'resolved': reg, 'dependencies': {'b': {'version': '2.0.0', 'resolved': reg}}}}}))
    assert F.ler_pacotes(f)[0] == [('a', '1.0.0', 'npm'), ('b', '2.0.0', 'npm')]


def test_arquivos_que_nao_servem(tmp_path):
    for nome, texto in (('yarn.lock', 'x'), ('package.json', '{"dependencies":{}}'), ('package-lock.json', '{cortado')):
        (tmp_path / nome).write_text(texto)
        with pytest.raises(SystemExit):
            F.ler_pacotes(tmp_path / nome)
    with pytest.raises(SystemExit):
        F.ler_pacotes(tmp_path / 'nada.txt')


def test_requirements_do_powershell_e_senha_escondida(tmp_path):
    f = tmp_path / 'requirements.txt'
    f.write_text('--index-url https://ana:segredo@exemplo.test/simple\nx @ https://ana:segredo@exemplo.test/x.whl?token=abc\nflask==3.0\n', encoding='utf-16')
    certos, fora, _ = F.ler_pacotes(f)
    assert certos == [] and len(fora) == 3 and 'segredo' not in str(fora) and 'abc' not in str(fora)
    assert F.ler_pacotes(f, publicos=True)[0] == [('flask', '3.0', 'PyPI')]


def test_nome_pulado_nao_sai_do_computador(tmp_path, monkeypatch, capsys):
    visto = []
    monkeypatch.setattr(F, 'consultar_falhas', lambda p: visto.extend(p) or ([], {}))
    monkeypatch.setattr(F, 'conferir_registro', lambda p: visto.extend(p) or {})
    monkeypatch.setattr(F, 'consultar_ataques', lambda: None)
    f = tmp_path / 'requirements.txt'
    f.write_text('interno==1.0\nflask==3.0\n')
    F.principal([str(f), '--saida', str(tmp_path / 's'), '--pular', 'Interno'])
    assert set(visto) == {('flask', '3.0', 'PyPI')} and 'interno (você pediu para pular)' in capsys.readouterr().out


def registro(existe, erro=None):
    """Registro oficial de mentira. Fora de `existe`, responde 404 ou o erro pedido."""
    pedidos = []

    def buscar(url, corpo=None):
        pedidos.append(url)
        for nome, versao in existe:
            if url in (F.PYPI.format(nome, versao), F.NPM.format(nome.replace('/', '%2F'), versao)):
                return {'info': {'name': nome}, 'name': nome}
        raise erro or urllib.error.HTTPError(url, 404, 'Not Found', None, None)
    buscar.pedidos = pedidos
    return buscar


def rodar(tmp_path, monkeypatch, capsys, nome, conteudo, reg, *opcoes):
    """Roda o programa inteiro com o OSV dizendo que não achou nada."""
    osv = base({}, {})
    visto = []

    def buscar(url, corpo=None):
        if url.startswith(F.OSV):
            visto.extend(q['package']['name'] for q in corpo['queries'])
            return osv(url, corpo)
        return reg(url, corpo)
    monkeypatch.setattr(F, 'consultar_falhas', lambda p: FALHAS(p, buscar))
    monkeypatch.setattr(F, 'conferir_registro', lambda p: CONFERIR(p, buscar))
    monkeypatch.setattr(F, 'consultar_ataques', lambda: None)
    f = tmp_path / nome
    f.write_text(conteudo)
    codigo = F.principal([str(f), '--saida', str(tmp_path / 's'), *opcoes])
    return codigo, capsys.readouterr().out, (tmp_path / 's/fila.html').read_text(encoding='utf-8'), visto


@pytest.mark.parametrize('linha', ['pacote-inventado-teste-sk13==1.0.0', 'flask==99.99.99'])
def test_pacote_ou_versao_que_nao_existe_e_nao_sei(tmp_path, monkeypatch, capsys, linha):
    codigo, saida, html, _ = rodar(tmp_path, monkeypatch, capsys, 'requirements.txt', linha, registro([('flask', '3.0')]))
    assert codigo == 2
    for t in (saida, html):
        assert 'NÃO SEI' in t and 'não achei no PyPI' in t and 'Nenhuma falha conhecida' not in t


@pytest.mark.parametrize('erro', [OSError('fora do ar'), urllib.error.HTTPError('u', 503, 'x', None, None), ValueError('não é JSON')])
def test_registro_fora_do_ar_e_nao_sei(tmp_path, monkeypatch, capsys, erro):
    reg = registro([], erro)
    codigo, saida, _, _ = rodar(tmp_path, monkeypatch, capsys, 'requirements.txt', '\n'.join(f'p{i}==1.0' for i in range(9)), reg)
    assert codigo == 2 and saida.count('o PyPI não confirmou se existe') == 9 and 'Nenhuma falha conhecida' not in saida
    assert len(reg.pedidos) == 3  # três falhas seguidas bastam


def test_registro_que_responde_outra_coisa_nao_confirma():
    for resposta in ({}, {'info': {'name': 'outro'}}, {'info': None}, 'texto', None):
        assert F.conferir_registro([('flask', '3.0', 'PyPI')], lambda u, c=None: resposta)


def test_so_o_que_existe_conta_como_conferido(tmp_path, monkeypatch, capsys):
    codigo, saida, html, _ = rodar(tmp_path, monkeypatch, capsys, 'requirements.txt', 'flask==3.0\nflaskk==3.0\n', registro([('flask', '3.0')]))
    assert codigo == 0 and 'Pacotes conferidos: 1. Sem conferir: 1.' in saida and 'flaskk 3.0 (não achei no PyPI' in saida and 'O resto ficou sem conferir' in saida
    assert 'Confirmados: 1 de 2 sem alerta' in html
    g = json.loads((tmp_path / 's/respostas.json').read_text(encoding='utf-8'))
    assert g['confirmados'] == [['flask', '3.0', 'PyPI']]
    F.principal([str(tmp_path / 'requirements.txt'), '--respostas', str(tmp_path / 's'), '--saida', str(tmp_path / 't')])
    assert 'Pacotes conferidos: 1. Sem conferir: 1.' in capsys.readouterr().out


SEM_RESOLVED = json.dumps({'lockfileVersion': 3, 'packages': {'node_modules/bom': {'version': '1.0.0', 'resolved': 'https://registry.npmjs.org/bom.tgz'}, 'node_modules/@casa/interno': {'version': '1.0.0'}}})


def test_npm_sem_origem_nao_sai_do_computador(tmp_path, monkeypatch, capsys):
    reg = registro([])
    codigo, saida, html, visto = rodar(tmp_path, monkeypatch, capsys, 'package-lock.json', SEM_RESOLVED, reg)
    assert '@casa/interno' not in visto and 'bom' in visto and reg.pedidos == []  # origem provada dispensa o registro
    assert codigo == 0 and 'Pacotes conferidos: 1. Sem conferir: 1.' in saida and '--sao-publicos' in saida and '@casa/interno' in html


def test_npm_sem_origem_com_permissao_passa_pelo_registro(tmp_path, monkeypatch, capsys):
    _, saida, _, visto = rodar(tmp_path, monkeypatch, capsys, 'package-lock.json', SEM_RESOLVED, registro([]), '--sao-publicos')
    assert '@casa/interno' in visto and '@casa/interno 1.0.0 (não achei no npm' in saida
    _, saida, _, _ = rodar(tmp_path, monkeypatch, capsys, 'package-lock.json', SEM_RESOLVED, registro([('@casa/interno', '1.0.0')]), '--sao-publicos')
    assert 'Pacotes conferidos: 2. Sem conferir: 0.' in saida


@pytest.mark.parametrize('opcao', ['--index-url https://exemplo.test/simple', '--extra-index-url=https://exemplo.test/simple', '-i https://exemplo.test/simple', '-f ./rodas'])
def test_lista_com_outro_endereco_nao_manda_os_nomes(tmp_path, monkeypatch, capsys, opcao):
    codigo, saida, _, visto = rodar(tmp_path, monkeypatch, capsys, 'requirements.txt', opcao + '\ninterno==1.0\n', registro([]))
    assert codigo == 2 and visto == [] and 'interno (a lista não prova que é público' in saida


def test_endereco_do_proprio_pypi_nao_atrapalha(tmp_path):
    f = tmp_path / 'requirements.txt'
    f.write_text('--index-url https://pypi.org/simple\nflask==3.0\n')
    assert F.ler_pacotes(f)[0] == [('flask', '3.0', 'PyPI')]


def test_planilha_nao_recebe_formula():
    assert F.celula('=HYPERLINK("x")').startswith("'=") and F.celula('6.4.6') == '6.4.6' and F.celula(3) == 3


def test_pagina_nao_executa_texto_da_base():
    a = alerta()
    a['resumo'] = '<script>alert(1)</script>'
    h = F.pagina(F.montar_fila([a], {}, LISTA), 1, ['<b>x'], 'hoje', ['f'])
    assert '<script' not in h and '<b>x' not in h


def test_exemplo_da_aula(tmp_path, capsys):
    assert F.principal([str(AQUI / 'exemplo/package-lock.json'), '--respostas', str(AQUI / 'exemplo'), '--saida', str(tmp_path)]) == 0
    t = capsys.readouterr().out
    assert 'Alertas: 21, em 3 pacotes.' in t and 'SIM 2 · NÃO SEI 1 · NÃO 18' in t
    assert t.index('1. vite') < t.index('2. esbuild') < t.index('3. form-data')
    F.principal([str(AQUI / 'exemplo/package-lock.json'), '--respostas', str(AQUI / 'exemplo'), '--saida', str(tmp_path), '--sem-lista'])
    assert 'SIM 0 · NÃO SEI 21 · NÃO 0' in capsys.readouterr().out


def test_exemplo_das_fotos(tmp_path, capsys):
    assert F.principal([str(AQUI / 'exemplo-fotos/requirements.txt'), '--respostas', str(AQUI / 'exemplo-fotos'), '--saida', str(tmp_path)]) == 0
    assert 'Pacotes conferidos: 3. Sem conferir: 1.' in capsys.readouterr().out


def test_respostas_de_outra_lista_sao_recusadas(tmp_path):
    f = tmp_path / 'requirements.txt'
    f.write_text('pillow==1.0\n')
    with pytest.raises(SystemExit):
        F.principal([str(f), '--respostas', str(AQUI / 'exemplo'), '--saida', str(tmp_path)])


def test_planilha_mostra_o_que_nao_foi_conferido(tmp_path, monkeypatch):
    monkeypatch.setattr(F, 'consultar_ataques', lambda *a: None)      # sem internet
    monkeypatch.setattr(F, 'consultar_chance', lambda *a: {})
    F.principal([str(AQUI / 'exemplo/package-lock.json'), '--respostas', str(AQUI / 'exemplo'), '--saida', str(tmp_path)])
    antes = (tmp_path / 'fila.csv').read_text(encoding='utf-8-sig')
    assert 'não conferido' not in antes
    lista = tmp_path / 'requirements.txt'
    lista.write_text('interno @ https://exemplo.invalid/interno.whl\n', encoding='utf-8')
    F.principal([str(lista), '--saida', str(tmp_path)])
    depois = (tmp_path / 'fila.csv').read_text(encoding='utf-8-sig')
    assert 'interno' in depois and 'não conferido' in depois and F.NAO_SEI in depois


def test_consulta_que_falha_nao_deixa_planilha_velha(tmp_path, monkeypatch):
    lista = str(AQUI / 'exemplo/package-lock.json')
    F.principal([lista, '--respostas', str(AQUI / 'exemplo'), '--saida', str(tmp_path)])
    assert (tmp_path / 'fila.csv').is_file()

    def cai(pacotes):
        raise OSError('sem rede')
    monkeypatch.setattr(F, 'consultar_falhas', cai)
    assert F.principal([lista, '--saida', str(tmp_path)]) == 2
    assert not (tmp_path / 'fila.csv').exists()
    assert 'NÃO SEI' in (tmp_path / 'fila.html').read_text(encoding='utf-8')
