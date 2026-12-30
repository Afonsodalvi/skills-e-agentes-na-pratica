"""Troca o fundo das fotos de produto por branco, no seu computador.

Uso:  python foto_limpa.py entrada saida

O programa olha cada foto duas vezes, inteira e de perto. Abra
saida/conferir.html, compare no fundo rosa e use a versão que não errou.
As fotos originais não são alteradas.
"""
import argparse, csv, hashlib, html, os, re, sys, unicodedata
from pathlib import Path
from urllib.parse import quote

import numpy as np
from PIL import Image, ImageOps

# O modelo padrão do rembg (bria-rmbg) exige acordo pago para uso comercial.
# Por isso o nome do modelo é sempre dito. A licença do u2net e a resposta do
# autor sobre os pesos estão em laudo.md. A soma prova que o arquivo baixado
# é o mesmo que foi examinado. Ela não prova licença.
MODELO = "u2net"
SOMA = "8d10d2f3bb75ae3b6d527c77944fc5e7dcd94b29809d47a739a7a728a912b491"
OLHADAS = {"inteira": "foto inteira", "de-perto": "de perto"}
MARGEM = 0.15        # sobra em volta do produto na segunda olhada
LADO = 1200          # lado do quadrado final, em pixels
OCUPA = 0.95         # quanto do quadro o produto pode ocupar
ROSA = (255, 0, 200)
TIPOS = {".jpg", ".jpeg", ".png", ".webp"}
NAO_LIDOS = {".heic", ".heif", ".avif", ".tif", ".tiff", ".bmp", ".gif"}


def nomes_de_saida(arquivos):
    """Um nome simples e único por foto, mesmo com produto.jpg e produto.jpeg."""
    usados, nomes = set(), {}
    for nome in arquivos:
        p = Path(nome)
        limpo = unicodedata.normalize("NFKD", p.stem).encode("ascii", "ignore").decode().lower()
        base = re.sub(r"[^a-z0-9]+", "-", limpo).strip("-") or "foto"
        tentativa, n = base, 2
        while tentativa in usados:
            tentativa, n = f"{base}-{n}", n + 1
        usados.add(tentativa)
        nomes[nome] = tentativa
    return nomes


def endereco(caminho, pasta):
    """Caminho para usar em src e href, com espaço, # e acento codificados."""
    try:
        return quote(Path(os.path.relpath(caminho, pasta)).as_posix())
    except ValueError:  # Windows, com as pastas em discos diferentes
        return Path(caminho).resolve().as_uri()


def caixa_do_produto(alfa):
    """Menor retângulo com o que sobrou depois do recorte."""
    linhas = np.where((alfa > 25).any(axis=1))[0]
    colunas = np.where((alfa > 25).any(axis=0))[0]
    if len(linhas) == 0:
        return None
    return int(colunas[0]), int(linhas[0]), int(colunas[-1]) + 1, int(linhas[-1]) + 1


def chegar_perto(caixa, tamanho):
    """A caixa do produto com uma margem, sem sair da foto."""
    x0, y0, x1, y1 = caixa
    m = int(max(x1 - x0, y1 - y0) * MARGEM)
    return max(0, x0 - m), max(0, y0 - m), min(tamanho[0], x1 + m), min(tamanho[1], y1 + m)


def duas_olhadas(foto, recortar):
    """Recorta a foto inteira e depois só a região do produto, sem o resto da cena."""
    inteira = recortar(foto)
    caixa = caixa_do_produto(np.array(inteira)[:, :, 3])
    if caixa is None:
        return {"inteira": inteira, "de-perto": inteira}
    regiao = chegar_perto(caixa, foto.size)
    perto = Image.new("RGBA", foto.size, (0, 0, 0, 0))
    perto.paste(recortar(foto.crop(regiao)), regiao[:2])
    return {"inteira": inteira, "de-perto": perto}


def avisos(alfa, caixa):
    a, (h, w) = [], alfa.shape
    x0, y0, x1, y1 = caixa
    if x0 <= 1 or y0 <= 1 or x1 >= w - 1 or y1 >= h - 1:
        a.append("encosta na borda da foto")
    dentro = alfa[y0:y1, x0:x1]
    incerto = ((dentro > 25) & (dentro < 230)).sum() / max((dentro > 25).sum(), 1)
    if incerto > 0.05:
        a.append(f"recorte incerto em {incerto:.0%}")
    if max(x1 - x0, y1 - y0) < 500:
        a.append(f"produto pequeno, {max(x1 - x0, y1 - y0)} px")
    return a


def quadro(rgba, caixa, fundo):
    """Produto no centro de um quadrado. Reduz se for grande, nunca amplia."""
    peca = rgba.crop(caixa)
    escala = min(LADO * OCUPA / max(peca.size), 1)
    if escala < 1:
        peca = peca.resize([round(v * escala) for v in peca.size], Image.LANCZOS)
    tela = Image.new("RGBA", (LADO, LADO), (*fundo, 255))
    tela.alpha_composite(peca, ((LADO - peca.width) // 2, (LADO - peca.height) // 2))
    return tela.convert("RGB")


def pagina(linhas, saida):
    """linhas: (foto original, nome de saída, [(olhada, avisos)])"""
    corpo = ""
    for original, nome, opinioes in linhas:
        cartoes = f'<figure><img src="{html.escape(endereco(original, saida))}" alt=""><figcaption>original</figcaption></figure>'
        for o, a in opinioes:
            cartoes += (f'<figure><a href="{o}/{nome}.jpg"><img src="{o}/{nome}-confira.jpg" alt="Recorte, {OLHADAS[o]}"></a>'
                        f'<figcaption><b>{OLHADAS[o]}</b><br>{html.escape("; ".join(a) or "sem aviso")}</figcaption></figure>')
        corpo += f"<h2>{html.escape(Path(original).name)}</h2><div>{cartoes}</div>"
    (saida / "conferir.html").write_text(
        '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        "<title>Conferir recortes</title><style>body{font:18px/1.45 system-ui;margin:24px;background:#f6f4ee;color:#112e3a}"
        "div{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}figure{margin:0;background:#fff;"
        "border-radius:14px;overflow:hidden}img{width:100%;aspect-ratio:1;object-fit:contain;display:block;background:#e3e9e4}"
        "h2{overflow-wrap:anywhere}figcaption{padding:12px 16px}</style><h1>Qual recorte acertou?</h1><p>Rosa no meio do produto é "
        "pedaço que sumiu. Resto de mesa em volta é pedaço que sobrou. Clique na escolhida para abrir a versão com fundo branco.</p>"
        + corpo + "</html>", encoding="utf-8")


def abrir_modelo():
    """Baixa o modelo na primeira vez e confere se é o arquivo examinado no laudo."""
    # O onnxruntime, que roda o modelo, manda dados de uso para a Microsoft se ninguém desligar.
    os.environ["ORT_DISABLE_TELEMETRY"] = "1"
    from rembg import new_session, remove
    from rembg.sessions.u2net import U2netSession
    arquivo = U2netSession.download_models()
    with open(arquivo, "rb") as a:
        if hashlib.file_digest(a, "sha256").hexdigest() != SOMA:
            sys.exit(f"{arquivo} não é o arquivo examinado no laudo. Apague e rode de novo.")
    sessao = new_session(MODELO)
    return lambda foto: remove(foto, session=sessao)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("entrada", type=Path)
    p.add_argument("saida", type=Path)
    o = p.parse_args()
    if o.entrada.resolve() == o.saida.resolve():
        sys.exit("Use pastas diferentes, para não gravar por cima das originais.")
    fotos = sorted(f for f in o.entrada.glob("*") if f.suffix.lower() in TIPOS)
    for f in sorted(o.entrada.glob("*")):
        if f.suffix.lower() in NAO_LIDOS:
            print(f"  {f.name}: não leio esse tipo, salve como JPG")
    if not fotos:
        sys.exit(f"Nenhuma foto em {o.entrada}")
    nomes = nomes_de_saida([f.name for f in fotos])
    for v in OLHADAS:
        (o.saida / v).mkdir(parents=True, exist_ok=True)
    print("Preparando o modelo. Na primeira vez, pode passar de um minuto.")
    recortar = abrir_modelo()
    print(f"{MODELO} · arquivo conferido")
    puladas = 0
    linhas, tabela = [], [["foto", "olhada", "arquivo", "avisos"]]
    for f in fotos:
        try:
            foto = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        except (OSError, ValueError, Image.DecompressionBombError):
            print(f"  {f.name}: não consegui abrir, pulei. A foto pode estar corrompida.")
            tabela.append([f.name, "", "", "não abriu"])
            puladas += 1
            continue
        nome, opinioes = nomes[f.name], []
        for v, rgba in duas_olhadas(foto, recortar).items():
            alfa = np.array(rgba)[:, :, 3]
            caixa = caixa_do_produto(alfa)
            a = avisos(alfa, caixa) if caixa else ["nada encontrado"]
            caixa = caixa or (0, 0, *rgba.size)
            quadro(rgba, caixa, (255, 255, 255)).save(o.saida / v / f"{nome}.jpg", quality=92)
            quadro(rgba, caixa, ROSA).save(o.saida / v / f"{nome}-confira.jpg", quality=92)
            opinioes.append((v, a))
            tabela.append([f.name, v, f"{v}/{nome}.jpg", "; ".join(a)])
            print(f"  {f.name}, {OLHADAS[v]}: {'; '.join(a) or 'sem aviso'}")
        linhas.append((f, nome, opinioes))
    if not linhas:
        sys.exit("Nenhuma foto abriu. Confira os arquivos da pasta de entrada.")
    pagina(linhas, o.saida)
    with open(o.saida / "relatorio.csv", "w", newline="", encoding="utf-8") as c:
        csv.writer(c).writerows(tabela)
    print(f"Fotos: {len(fotos) - puladas}. Olhadas em cada uma: {len(OLHADAS)}. Abra {o.saida}/conferir.html")


if __name__ == "__main__":
    main()
