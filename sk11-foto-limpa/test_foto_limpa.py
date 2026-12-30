import re, subprocess, sys
from urllib.parse import unquote
import numpy as np
from PIL import Image
import foto_limpa as f


def peca(w, h, pw, ph, x=None, y=None):
    a = np.zeros((h, w, 4), "uint8")
    x = (w - pw) // 2 if x is None else x
    y = (h - ph) // 2 if y is None else y
    a[y:y + ph, x:x + pw] = (10, 90, 200, 255)
    return Image.fromarray(a)


def rodar(monkeypatch, entrada, saida):
    """Roda o programa inteiro com um recorte de mentira, sem baixar o modelo."""
    def recorte(foto):
        r = foto.convert("RGBA")
        r.putalpha(Image.fromarray(np.array(peca(*foto.size, foto.width // 2, foto.height // 2))[:, :, 3]))
        return r
    monkeypatch.setattr(f, "abrir_modelo", lambda: recorte)
    monkeypatch.setattr(sys, "argv", ["foto_limpa.py", str(entrada), str(saida)])
    f.main()
    return (saida / "conferir.html").read_text(encoding="utf-8")


def test_so_abre_o_modelo_examinado(monkeypatch, tmp_path):
    # Confere qual modelo o programa pede e recusa arquivo trocado. Não é prova de licença.
    import rembg
    from rembg.sessions.u2net import U2netSession
    pedidos, falso = [], tmp_path / "u2net.onnx"
    falso.write_bytes(b"outro arquivo")
    monkeypatch.setattr(U2netSession, "download_models", classmethod(lambda c, *a, **k: str(falso)))
    monkeypatch.setattr(rembg, "new_session", lambda *a, **k: pedidos.append(a))
    try:
        f.abrir_modelo()
        assert False, "aceitou um arquivo diferente"
    except SystemExit as e:
        assert "laudo" in str(e) and pedidos == []
    monkeypatch.setattr(f, "SOMA", __import__("hashlib").sha256(b"outro arquivo").hexdigest())
    f.abrir_modelo()
    assert pedidos == [("u2net",)]


def test_nomes_repetidos_nao_se_apagam(monkeypatch, tmp_path):
    entrada, saida = tmp_path / "fotos #1 da loja", tmp_path / "saida"
    entrada.mkdir()
    nomes = ["produto.jpg", "produto.jpeg", "Produto #2.jpg", "produto-2.png", "xícara 50%.jpg", "写真.webp"]
    for n in nomes:
        Image.new("RGB", (900, 700), (90, 60, 30)).save(entrada / n)
    t = rodar(monkeypatch, entrada, saida)
    assert len(list(saida.glob("*/*.jpg"))) == len(nomes) * 4
    links = re.findall(r'href="([^"]+)"', t)
    assert len(links) == len(set(links)) == len(nomes) * 2
    enderecos = links + re.findall(r'src="([^"]+)"', t)
    assert len(enderecos) == len(nomes) * 5
    for e in enderecos:
        assert "#" not in e and "?" not in e and " " not in e
        assert (saida / unquote(e)).is_file(), e


def test_tres_nomes_do_parecer(monkeypatch, tmp_path):
    (tmp_path / "e").mkdir()
    for n in ("produto.jpg", "produto.jpeg", "Produto #2.jpg"):
        Image.new("RGB", (900, 700), (90, 60, 30)).save(tmp_path / "e" / n)
    t = rodar(monkeypatch, tmp_path / "e", tmp_path / "s")
    assert len(list((tmp_path / "s").glob("*/*.jpg"))) == 12
    assert len(set(re.findall(r'href="([^"]+)"', t))) == 6


def test_de_perto_olha_so_a_regiao_do_produto():
    vistos = []
    def recorte(foto):
        vistos.append(foto.size)
        return peca(*foto.size, 200, 100) if len(vistos) == 1 else peca(*foto.size, 150, 80)
    r = f.duas_olhadas(Image.new("RGB", (1000, 800)), recorte)
    assert vistos == [(1000, 800), (260, 160)]
    assert r["de-perto"].size == (1000, 800)
    assert f.caixa_do_produto(np.array(r["de-perto"])[:, :, 3]) == (425, 360, 575, 440)


def test_foto_sem_produto_nao_quebra():
    vazio = lambda foto: Image.new("RGBA", foto.size, (0, 0, 0, 0))
    assert f.caixa_do_produto(np.array(f.duas_olhadas(Image.new("RGB", (50, 50)), vazio)["de-perto"])[:, :, 3]) is None


def test_quadrado_com_fundo_branco_puro():
    r = peca(3000, 2000, 2400, 1000)
    q = f.quadro(r, f.caixa_do_produto(np.array(r)[:, :, 3]), (255, 255, 255))
    assert q.size == (1200, 1200) and q.getpixel((0, 0)) == (255, 255, 255)


def test_produto_grande_ocupa_95_por_cento():
    r = peca(3000, 2000, 2400, 1000)
    q = np.array(f.quadro(r, f.caixa_do_produto(np.array(r)[:, :, 3]), (255, 255, 255)))
    colunas = np.where((q != 255).any(axis=(0, 2)))[0]
    assert abs((colunas[-1] - colunas[0] + 1) / 1200 - 0.95) < 0.01


def test_foto_pequena_nao_e_esticada():
    r = peca(600, 400, 300, 200)
    q = np.array(f.quadro(r, f.caixa_do_produto(np.array(r)[:, :, 3]), (255, 255, 255)))
    colunas = np.where((q != 255).any(axis=(0, 2)))[0]
    assert colunas[-1] - colunas[0] + 1 == 300


def test_avisa_quando_encosta_na_borda():
    alfa = np.array(peca(1000, 1000, 600, 600, y=400))[:, :, 3]
    assert "encosta na borda da foto" in f.avisos(alfa, f.caixa_do_produto(alfa))


def test_nao_grava_por_cima_das_originais(tmp_path):
    Image.new("RGB", (50, 50)).save(tmp_path / "a.jpg")
    r = subprocess.run([sys.executable, f.__file__, str(tmp_path), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0 and "pastas diferentes" in r.stderr


def test_foto_corrompida_e_pulada_e_as_outras_saem(tmp_path, monkeypatch, capsys):
    e, s = tmp_path / "e", tmp_path / "s"
    e.mkdir()
    (e / "a-ruim.jpg").write_bytes(b"isto nao e uma foto")
    Image.new("RGB", (900, 900), (200, 200, 200)).save(e / "b-boa.jpg")
    monkeypatch.setattr(f, "abrir_modelo", lambda: lambda foto: peca(foto.width, foto.height, 300, 300))
    monkeypatch.setattr(sys, "argv", ["foto_limpa.py", str(e), str(s)])
    f.main()
    assert (s / "inteira" / "b-boa.jpg").is_file() and (s / "conferir.html").is_file()
    assert "a-ruim.jpg: não consegui abrir" in capsys.readouterr().out
    assert "a-ruim.jpg,,,não abriu" in (s / "relatorio.csv").read_text(encoding="utf-8")


def test_nenhuma_foto_abre_para_com_erro(tmp_path, monkeypatch):
    e = tmp_path / "e"
    e.mkdir()
    (e / "a.jpg").write_bytes(b"isto nao e uma foto")
    monkeypatch.setattr(f, "abrir_modelo", lambda: None)
    monkeypatch.setattr(sys, "argv", ["foto_limpa.py", str(e), str(tmp_path / "s")])
    try:
        f.main()
    except SystemExit as erro:
        assert "Nenhuma foto abriu" in str(erro.code)
    else:
        assert False, "terminou como se tivesse dado certo"


def test_telemetria_desligada_antes_do_modelo():
    codigo = open(f.__file__, encoding="utf-8").read()
    assert codigo.index("ORT_DISABLE_TELEMETRY") < codigo.index("from rembg import")
