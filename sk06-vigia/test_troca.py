from test_vigia import F,I,VENDA,rodar,decidir,ler
def test_incerteza():
    msg=f'ISBN {I}\nEdição impressa está esgotada. Informação ainda não confirmada.'
    r,e=rodar([VENDA+'25,00',msg,VENDA+'25,00'])
    assert [s for s,m in r]==[True,False,False]
    assert not ler(msg,F)['ok']
    a=rodar([VENDA+'25,00'])[1]
    assert decidir(ler(msg,F),F,a)[2]==a
def test_produtos_com_mesmo_total():
    est=rodar([VENDA+'25,00'])[1]
    f=dict(F,isbn="1234567890123",produto="Livro B")
    obs=ler("ISBN 1234567890123 edição impressa R$ 25,00",f)
    m,s,est=decidir(obs,f,est)
    assert s
    assert not decidir(obs,f,est)[1]
def test_esgotada_simples():
    msg=f'ISBN {I}\nEdição impressa está esgotada.'
    assert [s for s,m in rodar([VENDA+'25,00',msg,VENDA+'25,00'])[0]]==[True,False,True]

def test_ressalva_separada():
    for meio in ('\n',' | ','; '):
        msg=f'ISBN {I}\nEdição impressa está esgotada.{meio}Informação ainda não confirmada.'
        assert not ler(msg,F)['ok']
        assert [a for a,m in rodar([VENDA+'25,00',msg,VENDA+'25,00'])[0]]==[True,False,False]
def test_volta_ao_primeiro_livro():
    b=dict(F,isbn="1234567890123",produto="Livro B")
    est={}
    for ficha,esperado in [(F,True),(b,True),(F,False),(b,False)]:
        obs=ler(f"ISBN {ficha['isbn']} edição impressa R$ 25,00",ficha)
        _,avisa,est=decidir(obs,ficha,est)
        assert avisa==esperado
def test_estado_antigo_sem_identificacao():
    e={'ultimo_aviso':'impressa|37.00'}
    obs=ler(VENDA+'25,00',F)
    _,avisa,novo=decidir(obs,F,e)
    assert avisa and not decidir(obs,F,novo)[1]
    assert e=={'ultimo_aviso':'impressa|37.00'}
def test_ressalva_na_pagina_salva():
    from pathlib import Path
    s=Path(__file__).with_name('pagina-2026-12-25.txt').read_text(encoding='utf-8')
    for msg in ('Informação ainda não confirmada.','Dúvida sobre o aviso.'):
        for texto in (s.replace('Baixar PDF',msg+'\nBaixar PDF'),s+'\n'+msg):
            assert not ler(texto,F)['ok']
