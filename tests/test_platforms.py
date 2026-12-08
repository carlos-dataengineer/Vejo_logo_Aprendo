import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills' / 'ver' / 'scripts'))
import platforms  # noqa: E402


class TestPlatforms(unittest.TestCase):
    def test_detecta_redes(self):
        casos = {
            'https://www.youtube.com/watch?v=abc': 'youtube',
            'https://youtu.be/abc': 'youtube',
            'https://www.tiktok.com/@perfil/video/123': 'tiktok',
            'https://vm.tiktok.com/ZMabc/': 'tiktok',
            'https://www.instagram.com/reel/Cxyz/': 'instagram',
            'https://fb.watch/abc/': 'facebook',
            'https://x.com/user/status/1': 'x',
            'https://www.kwai.com/@u/video/1': 'kwai',
            'https://www.linkedin.com/posts/x': 'linkedin',
            'https://exemplo.com.br/video': 'generic',
        }
        for url, esperado in casos.items():
            self.assertEqual(platforms.detect(url).id, esperado, url)

    def test_remove_rastreadores_e_mantem_id(self):
        self.assertEqual(platforms.normalize('https://www.youtube.com/watch?v=abc&si=XYZ&utm_source=x&t=30'),
                         'https://www.youtube.com/watch?v=abc&t=30')
        self.assertEqual(platforms.normalize('https://www.instagram.com/reel/C1/?igsh=abc#x'),
                         'https://www.instagram.com/reel/C1/')

    def test_colecoes(self):
        self.assertTrue(platforms.is_collection('https://www.tiktok.com/@perfil'))
        self.assertFalse(platforms.is_collection('https://www.tiktok.com/@perfil/video/1'))
        self.assertTrue(platforms.is_collection('https://www.instagram.com/perfil/'))
        self.assertFalse(platforms.is_collection('https://www.instagram.com/reel/C1/'))
        self.assertTrue(platforms.is_collection('https://www.youtube.com/playlist?list=PL1'))
        self.assertFalse(platforms.is_collection('https://www.youtube.com/watch?v=a&list=PL1'))
        self.assertTrue(platforms.is_collection('https://www.youtube.com/@canal/shorts'))

    def test_dica_de_login(self):
        self.assertIsNotNone(platforms.detect('https://instagram.com/reel/a').login_hint)
        self.assertIsNone(platforms.detect('https://youtu.be/a').login_hint)


if __name__ == '__main__':
    unittest.main()
