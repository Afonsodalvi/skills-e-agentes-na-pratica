"""python3 -m unittest -v   (não precisa instalar nada)"""
import subprocess, tempfile, unittest
from pathlib import Path
from unittest import mock
import reel
from reel import achar, dividir, escrever_srt, folga, ler_srt, trecho

SRT = '''1
00:00:01,000 --> 00:00:03,000
Leia com calma.

2
00:00:03,500 --> 00:00:07,000
Esta é a página real, no dia vinte e cinco de dezembro.

3
00:00:07,100 --> 00:00:09,000
O robô leu certo
e entendeu errado.

4
00:00:09,050 --> 00:00:10,000
Leia com calma.
'''


class Testes(unittest.TestCase):
    def setUp(self):
        self.f = ler_srt(SRT)

    def test_le_quatro_falas_e_junta_linhas(self):
        self.assertEqual(len(self.f), 4)
        self.assertEqual(self.f[2][2], 'O robô leu certo e entendeu errado.')

    def test_arquivo_do_windows(self):
        self.assertEqual(ler_srt('\ufeff' + SRT.replace('\n', '\r\n')), self.f)

    def test_acha_sem_acento_e_sem_pontuacao(self):
        self.assertEqual(achar(self.f, 'esta e a PAGINA real'), [(1, 1)])

    def test_nao_acha_pedaco_de_palavra(self):
        self.assertEqual(achar(self.f, 'cal'), [])

    def test_frase_que_passa_para_a_legenda_seguinte(self):
        self.assertEqual(achar(self.f, 'de dezembro. O robô leu'), [(1, 2)])

    def test_legendas_sobrepostas_nao_empilham(self):
        f = ler_srt(SRT.replace('00:00:03,000', '00:00:05,000'))
        self.assertEqual(f[0][1], f[1][0])

    def test_trecho(self):
        self.assertEqual(trecho(self.f, 'Esta é a página', 'entendeu errado'), (1, 2))

    def test_frase_repetida_para(self):
        with self.assertRaises(SystemExit):
            trecho(self.f, 'Leia com calma', 'entendeu errado')

    def test_frase_ausente_para(self):
        with self.assertRaises(SystemExit):
            trecho(self.f, 'Esta é a página', 'não existe')

    def test_folga_nao_encosta_na_vizinha(self):
        a, b = folga(self.f, 1, 2)
        self.assertAlmostEqual(a, 3.25)
        self.assertGreater(b, 9.0)
        self.assertLess(b, 9.05)

    def test_dividir_guarda_texto_tempo_e_limite(self):
        p = dividir(self.f[1])
        self.assertEqual(' '.join(x[2] for x in p), self.f[1][2])
        self.assertTrue(all(len(x[2]) <= 34 for x in p))
        self.assertEqual((p[0][0], round(p[-1][1], 6)), (3.5, 7.0))
        self.assertTrue(all(x[1] == y[0] for x, y in zip(p, p[1:])))

    def test_ida_e_volta(self):
        self.assertEqual(ler_srt(escrever_srt(self.f)), self.f)

    def test_duas_pessoas_juntas_viram_uma_legenda(self):
        f = ler_srt('1\n00:00:01,000 --> 00:00:03,000\nNão aceito.\n\n2\n00:00:01,000 --> 00:00:04,000\nEntão fechamos.\n\n3\n00:00:05,000 --> 00:00:06,000\nFim.\n')
        self.assertEqual(f, [(1, 4, 'Não aceito. Então fechamos.'), (5, 6, 'Fim.')])
        self.assertTrue(all(b > a for a, b, _ in f))

    def test_tempo_sem_hora_e_etiqueta_de_estilo(self):
        self.assertEqual(ler_srt('WEBVTT\n\n00:01.500 --> 00:03.000\n<i>Leia</i> com <font color="red">calma</font>.\n'), [(1.5, 3, 'Leia com calma.')])

    def test_nao_separa_vinte_de_e_cinco(self):
        p = [x[2] for x in dividir((0, 9, 'A reunião ficou para o dia vinte e cinco de dezembro, de manhã.'))]
        self.assertFalse(any(x.startswith('e cinco') for x in p), p)

    def roda(self, d, video=20.0, saiu=None, resposta='4 captions\n', codigo=0):
        Path(d, 'v.mp4').write_bytes(b'x')
        Path(d, 'l.srt').write_text(SRT, encoding='utf-8')
        saida = Path(d, 'r.mp4')
        def falso(cmd, **k):
            if 'edit' in cmd and not codigo:
                saida.write_bytes(b'x')
            return subprocess.CompletedProcess(cmd, codigo, resposta, '')
        dur = lambda x: video if str(x).endswith('v.mp4') else saiu if saiu is not None else 6.0
        with mock.patch('sys.argv', ['reel.py', str(Path(d, 'v.mp4')), str(Path(d, 'l.srt')), 'Esta é a página', 'entendeu errado', str(saida)]), \
                mock.patch.object(reel, 'duracao', dur), mock.patch.object(reel.shutil, 'which', lambda x: x), mock.patch.object(reel.subprocess, 'run', falso):
            reel.main()

    def test_tudo_certo_termina(self):
        with tempfile.TemporaryDirectory() as d:
            self.roda(d)
            self.assertTrue(Path(d, 'r-legendas.srt').exists())

    def test_legenda_de_outra_versao_para_antes(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit) as e:
            self.roda(d, video=6.0)
        self.assertIn('outra versão', str(e.exception))

    def test_reel_mais_curto_diz_o_que_faltou(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit) as e:
            self.roda(d, saiu=3.0)
        self.assertIn('entendeu errado', str(e.exception))

    def test_skill_gravou_menos_legendas(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(SystemExit) as e:
            self.roda(d, resposta='3 captions\n')
        self.assertIn('gravou 3 legendas', str(e.exception))

    def test_se_a_skill_parar_da_para_tentar_de_novo(self):
        with tempfile.TemporaryDirectory() as d:
            for _ in range(2):
                with self.assertRaises(SystemExit) as e:
                    self.roda(d, codigo=1)
                self.assertIn('A skill parou', str(e.exception))
            self.roda(d)

    def test_nao_apaga_a_legenda_corrigida(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, 'r-legendas.srt').write_text('corrigi na mão', encoding='utf-8')
            with self.assertRaises(SystemExit) as e:
                self.roda(d)
            self.assertIn('já existe', str(e.exception))
            self.assertEqual(Path(d, 'r-legendas.srt').read_text(encoding='utf-8'), 'corrigi na mão')


if __name__ == '__main__':
    unittest.main()
