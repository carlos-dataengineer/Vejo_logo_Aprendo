import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills' / 'evoluir' / 'scripts'))
import memoria  # noqa: E402


class TestMemoria(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['VLA_HOME'] = self.tmp.name

    def tearDown(self):
        os.environ.pop('VLA_HOME', None)
        self.tmp.cleanup()

    def tecnica(self, nome, descricao, **extra):
        return memoria.adicionar_tecnica({'nome': nome, 'descricao': descricao, **extra})

    def test_guarda_tecnica_sem_links_e_funde_duplicata(self):
        a = self.tecnica('Gancho com resultado', 'Mostre o resultado final nos primeiros segundos https://x.com/a',
                         categoria='gancho')
        self.assertEqual(a['acao'], 'criada')
        salvo = memoria.carregar('tecnicas')[0]
        self.assertNotIn('http', salvo['descricao'])
        b = self.tecnica('Gancho com o resultado', 'Mostre o resultado final nos primeiros segundos')
        self.assertEqual(b, {**b, 'acao': 'reforcada', 'id': a['id']})
        self.assertEqual(len(memoria.carregar('tecnicas')), 1)

    def test_texto_longo_e_cortado(self):
        self.tecnica('Longa', 'x ' * 2000)
        self.assertLessEqual(len(memoria.carregar('tecnicas')[0]['descricao']), memoria.MAX_TEXTO)

    def test_aprende_com_notas(self):
        boa = self.tecnica('Cronograma aprovado antes', 'Liste entregas em tópicos e peça aprovação antes de codar')['id']
        ruim = self.tecnica('Codar direto sem plano', 'Comece escrevendo código sem alinhar entregas de tópicos')['id']
        for nota, tec in ((5, boa), (5, boa), (1, ruim), (2, ruim)):
            pid = memoria.registrar_projeto({'titulo': 'skill de tópicos', 'tipo': 'skill'})['id']
            memoria.avaliar(pid, nota, [], [tec])
        r = memoria.recomendar('skill com entregas em tópicos', 'skill')
        nomes = [t['id'] for t in r['tecnicas']]
        self.assertEqual(nomes[0], boa)
        stats = {t['id']: t['sucesso'] for t in r['tecnicas']}
        self.assertGreater(stats[boa], stats[ruim])

    def test_ajustes_viram_alertas_e_maturidade(self):
        pid = memoria.registrar_projeto({'titulo': 'Plugin X', 'tipo': 'plugin'})['id']
        memoria.evento_cronograma(pid, 'ajustado', ['faltou exemplo de saída'])
        memoria.evento_cronograma(pid, 'aprovado', [])
        memoria.avaliar(pid, 4, ['mostrar exemplo'], [])
        alertas = memoria.recomendar('plugin novo', 'plugin')['alertas']
        self.assertTrue(any('faltou exemplo de saída' in a for a in alertas))
        m = memoria.maturidade(memoria.carregar('projetos'))
        self.assertEqual(m['aprovacao_de_primeira'], 0.0)
        self.assertEqual(m['nota_media'], 4.0)

    def test_recencia(self):
        self.assertAlmostEqual(memoria.peso_recencia(None), 1.0)
        antigo = '2000-01-01T00:00:00+00:00'
        self.assertLess(memoria.peso_recencia(antigo), 0.01)

    def test_cli_exportar_importar_esquecer(self):
        tid = self.tecnica('Teste', 'Faça algo útil')['id']
        self.assertEqual(memoria.esquecer(tid)['gaveta'], 'tecnicas')
        self.assertEqual(memoria.carregar('tecnicas'), [])
        arquivo = Path(self.tmp.name) / 'backup.json'
        arquivo.write_text(json.dumps({'tecnicas': [{'id': 'tec-1', 'nome': 'a', 'descricao': 'b'}]}), encoding='utf-8')
        memoria.main(['importar', str(arquivo)])
        self.assertEqual(len(memoria.carregar('tecnicas')), 1)


if __name__ == '__main__':
    unittest.main()
