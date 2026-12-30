"""Corta um trecho do vídeo pela frase, deixa na vertical com legenda e monta uma folha para você olhar.

Uso:  python3 reel.py video.mp4 legendas.srt "primeira frase" "última frase" saida.mp4
      python3 reel.py ... --simular      mostra o comando e não faz nada
      python3 reel.py ... --modo barras  faixas pretas (o padrão é desfocado)

Precisa de Python 3.10, Node 18 e FFmpeg 6.1 ou mais novos. O vídeo não sai do seu computador.
"""
import argparse, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

SKILL = 'ffmpeg-skill@5.5.1'          # versão que a gente examinou, veja laudo.md
LETRAS = 34                            # acima disso a legenda costuma passar de duas linhas. Letra larga ainda pode passar
MODOS = {'desfocado': ['--fit', 'blur'], 'barras': ['--bars'], 'corta': []}


def segundos(t):
    partes = [float(x) for x in t.replace(',', '.').split(':')]        # aceita 00:01:02,500 e 01:02.500
    return sum(x * 60 ** n for n, x in enumerate(reversed(partes)))


def relogio(t):
    ms = round(t * 1000)
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def ler_srt(texto):
    """Lista de (início, fim, texto). Aceita arquivo do Windows e legenda em várias linhas."""
    falas, juntas = [], []
    for bloco in re.split(r'\n\s*\n', texto.lstrip('\ufeff').replace('\r\n', '\n').strip()):
        m = re.search(r'([\d:,.]+)\s*-->\s*([\d:,.]+)[^\n]*\n(.*)', bloco, re.S)
        if m:
            falas.append((segundos(m[1]), segundos(m[2]), ' '.join(re.sub(r'</?[a-zA-Z][^>]*>|\{\\[^}]*\}', '', m[3]).split())))
    for a, b, t in sorted((f for f in falas if f[2] and f[1] > f[0]), key=lambda f: f[0]):
        # Duas pessoas falando juntas viram uma legenda só. Senão, uma delas ficaria sem tempo na tela.
        if juntas and a - juntas[-1][0] < 0.1:
            juntas[-1] = (juntas[-1][0], max(b, juntas[-1][1]), juntas[-1][2] + ' ' + t)
        else:
            juntas.append((a, b, t))
    falas = juntas
    # Uma legenda termina quando a próxima começa. Sem isso, elas empilham na tela.
    return [(a, min(b, falas[n + 1][0]) if n + 1 < len(falas) else b, t) for n, (a, b, t) in enumerate(falas)]


def simples(t):
    t = unicodedata.normalize('NFD', t.lower())
    return ' '.join(re.findall(r'[a-z0-9]+', ''.join(c for c in t if unicodedata.category(c) != 'Mn')))


def achar(falas, frase, a_partir=0):
    """(primeira, última) legenda de cada lugar em que a frase aparece, mesmo se ela passar de uma para outra."""
    alvo = simples(frase).split()
    if not alvo:
        raise SystemExit('A frase está vazia.')
    palavras = [(p, n) for n, f in enumerate(falas) if n >= a_partir for p in simples(f[2]).split()]
    k = len(alvo)
    return [(palavras[j][1], palavras[j + k - 1][1]) for j in range(len(palavras) - k + 1)
            if [p for p, _ in palavras[j:j + k]] == alvo]


def trecho(falas, primeira, ultima):
    a = achar(falas, primeira)
    if len(a) != 1:
        raise SystemExit(f'"{primeira}" aparece {len(a)} vezes na legenda. Copie um pedaço que apareça uma vez só.')
    b = achar(falas, ultima, a[0][0])
    if len(b) != 1:
        raise SystemExit(f'"{ultima}" aparece {len(b)} vezes depois do começo. Copie um pedaço que apareça uma vez só.')
    return a[0][0], b[0][1]


def folga(falas, a, b):
    """Começa e termina no silêncio: até 0,25 s, sem encostar na fala vizinha."""
    antes = falas[a][0] - (falas[a - 1][1] if a else 0)
    depois = falas[b + 1][0] - falas[b][1] if b + 1 < len(falas) else 0.25
    return falas[a][0] - min(0.25, max(0, antes) / 2), falas[b][1] + min(0.25, max(0, depois) / 2)


NUMEROS = set('vinte trinta quarenta cinquenta sessenta setenta oitenta noventa cento duzentos trezentos quatrocentos quinhentos mil'.split())


def dividir(fala, limite=LETRAS):
    """Quebra a legenda comprida em pedaços curtos, com o tempo repartido pelo tamanho."""
    ini, fim, texto = fala
    partes = ['']
    for p in texto.split():
        if partes[-1] and len(partes[-1]) + 1 + len(p) > limite:
            resto, _, ultima = partes[-1].rpartition(' ')
            if p == 'e' and resto and simples(ultima) in NUMEROS:      # não separa "vinte" de "e cinco"
                partes[-1] = resto
                p = ultima + ' e'
            partes.append(p)
        else:
            partes[-1] = (partes[-1] + ' ' + p).strip()
    if len(partes) > 1 and len(partes[-1]) < 10:          # não deixa palavra sozinha
        palavras = (partes[-2] + ' ' + partes[-1]).split()
        meio = min(range(1, len(palavras)), key=lambda n: abs(len(' '.join(palavras[:n])) - len(' '.join(palavras[n:]))))
        partes[-2:] = [' '.join(palavras[:meio]), ' '.join(palavras[meio:])]
    total, saida, t = sum(map(len, partes)), [], ini
    for p in partes:
        d = (fim - ini) * len(p) / total
        saida.append((t, t + d, p)); t += d
    return saida


def duracao(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        raise SystemExit(f'Não consegui medir {video}. Ele abre no seu computador?')


def escrever_srt(falas):
    return '\n'.join(f'{n}\n{relogio(a)} --> {relogio(b)}\n{t}\n' for n, (a, b, t) in enumerate(falas, 1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ('video', 'legendas', 'primeira', 'ultima', 'saida'):
        p.add_argument(n)
    p.add_argument('--modo', choices=MODOS, default='desfocado')
    p.add_argument('--simular', action='store_true')
    a = p.parse_args()
    video, saida = Path(a.video), Path(a.saida)
    if not video.is_file():
        raise SystemExit(f'Não achei {video}.')
    if saida.resolve() == video.resolve():
        raise SystemExit('Use outro nome na saída, para não gravar por cima do vídeo.')
    if not saida.parent.is_dir():
        raise SystemExit(f'A pasta {saida.parent} não existe.')
    curtas, folha = saida.with_name(saida.stem + '-legendas.srt'), saida.with_name(saida.stem + '-folha.jpg')
    for x in (saida, curtas, folha):       # a legenda que você corrigiu à mão também fica protegida
        if x.exists() and not a.simular:
            raise SystemExit(f'{x} já existe. Apague ou escolha outro nome para o Reel.')
    if curtas.resolve() == Path(a.legendas).resolve():
        raise SystemExit('Use outro nome na saída, para não gravar por cima da sua legenda.')
    for x in ('ffmpeg', 'ffprobe', 'npx'):
        if not shutil.which(x) and not a.simular:
            raise SystemExit('Falta o ' + ('Node. Baixe em nodejs.org' if x == 'npx' else 'FFmpeg. Baixe em ffmpeg.org') + ' e abra o terminal de novo.')
    try:
        falas = ler_srt(Path(a.legendas).read_text(encoding='utf-8-sig'))
    except FileNotFoundError:
        raise SystemExit(f'Não achei {a.legendas}.')
    except IsADirectoryError:
        raise SystemExit(f'{a.legendas} é uma pasta. Diga o arquivo de legenda.')
    except UnicodeDecodeError:
        raise SystemExit(f'{a.legendas} não está em UTF-8. Abra no editor de texto e salve com a codificação UTF-8.')
    if not falas:
        raise SystemExit(f'{a.legendas} não tem legenda em SRT.')
    i, f = trecho(falas, a.primeira, a.ultima)
    ini, fim = folga(falas, i, f)
    comando = [shutil.which('npx') or 'npx', '-y', SKILL, 'edit', str(video), '-o', str(saida), '--from', f'{ini:.2f}', '--to', f'{fim:.2f}',
               '--for', 'reels', *MODOS[a.modo], '--captions', str(curtas)]
    print(f'Trecho: {ini:.2f} s a {fim:.2f} s, {fim - ini:.1f} s. Legendas no arquivo: {f - i + 1}.')
    print(' '.join(f'"{c}"' if ' ' in c else c for c in ['npx', *comando[1:]]))
    if a.simular:
        return
    tamanho = duracao(video)
    if fim > tamanho + 0.5:
        raise SystemExit(f'A legenda vai até {fim:.1f} s, e o vídeo acaba em {tamanho:.1f} s. Essa legenda é de outra versão do vídeo?')
    prontas = [q for fala in falas for q in dividir(fala)]
    curtas.write_text(escrever_srt(prontas), encoding='utf-8')
    r = subprocess.run(comando, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    print(r.stdout, end='')
    if r.returncode:
        if not saida.exists():
            curtas.unlink()             # sem Reel, a próxima tentativa começa limpa
        raise SystemExit('A skill parou. Leia a mensagem acima.')
    meios = [(x + y) / 2 - ini for x, y, _ in prontas if ini <= x and y <= fim + 0.01]
    real = duracao(saida)
    fora = [p for (_, _, p), m in zip([q for q in prontas if ini <= q[0] and q[1] <= fim + 0.01], meios) if m > real]
    gravadas = re.search(r'^(\d+) captions', r.stdout, re.M)
    if gravadas and int(gravadas[1]) != len(meios):
        raise SystemExit(f'A skill gravou {gravadas[1]} legendas, e o trecho tem {len(meios)}. Não use este Reel sem conferir uma por uma.')
    if fora or real < fim - ini - 0.5:
        raise SystemExit(f'O Reel saiu com {real:.1f} s, e o trecho tem {fim - ini:.1f} s. Ficou de fora: ' + (' / '.join(fora) or 'o fim da última fala') + '. Não use este Reel.')
    escolha = '+'.join(f'eq(n,{round(m * 30)})' for m in meios)
    linhas = -(-len(meios) // 5)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(saida), '-vf',
                    f"fps=30,select='{escolha}',scale=300:-2,tile=5x{linhas}:padding=14:margin=14:color=white", '-frames:v', '1', str(folha)], check=True)
    print(f'\nAgora abra {folha.name}. São {len(meios)} legendas depois da quebra, uma por quadro. A nota da skill não olha isso por você.')


if __name__ == '__main__':
    main()
