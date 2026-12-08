import shutil
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'tools'))
import check_gavetas  # noqa: E402


class TestGavetas(unittest.TestCase):
    def test_repositorio_organizado(self):
        self.assertEqual(check_gavetas.checar(RAIZ), [])

    def test_detecta_bagunca(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / 'skills' / 'boa' / 'scripts').mkdir(parents=True)
            (raiz / 'skills' / 'boa' / 'SKILL.md').write_text('---\nname: outra\ndescription: x\n---\n', encoding='utf-8')
            (raiz / 'skills' / 'boa' / 'solto.py').write_text('', encoding='utf-8')
            (raiz / 'docs').mkdir()
            (raiz / 'docs' / 'Foto Legal.png').write_text('', encoding='utf-8')
            (raiz / 'rascunho.txt').write_text('', encoding='utf-8')
            erros = '\n'.join(check_gavetas.checar(raiz))
            self.assertIn('rascunho.txt', erros)
            self.assertIn('name "outra"', erros)
            self.assertIn('solto.py', erros)
            self.assertIn('não pertence à gaveta docs/', erros)
            self.assertIn('minúsculo', erros)


if __name__ == '__main__':
    unittest.main()
