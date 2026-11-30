import os
import tempfile
import unittest
from unittest import mock

from src.scrapers.norm_monitor import NormMonitor
from src.scrapers import norm_monitor as nm_module


class _FakeResponse:
    def __init__(self, status_code=200, text='contenido', content=b'contenido', url='https://x'):
        self.status_code = status_code
        self.text = text
        self.content = content
        self.url = url


class _FakeConfig:
    def __init__(self, data):
        self._data = data

    def get(self, key, default=None):
        return self._data.get(key, default)


class TestNormMonitor(unittest.TestCase):

    def setUp(self):
        # Redirigir el cache de hashes a un fichero temporal
        self.tmp = tempfile.NamedTemporaryFile(suffix='.json', delete=False)
        self.tmp.close()
        os.unlink(self.tmp.name)
        self._patch = mock.patch.object(nm_module, 'HASH_CACHE_PATH',
                                        new=nm_module.Path(self.tmp.name))
        self._patch.start()

    def tearDown(self):
        self._patch.stop()
        if os.path.exists(self.tmp.name):
            os.unlink(self.tmp.name)

    def _norm(self, url='https://example.com/n1'):
        return {
            'name': 'Norma Test', 'url': url, 'category': 'medio_ambiente',
            'source': 'UE', 'vigente': 'Si', 'norma': 'X/2025', 'fecha_pub': '2025-01-01',
        }

    def test_from_config_reads_norms(self):
        monitor = NormMonitor.from_config(_FakeConfig({'normas': [self._norm()]}))
        self.assertEqual(len(monitor.norms), 1)

    def test_filter_by_category(self):
        monitor = NormMonitor(norms=[self._norm()])
        result = monitor.fetch_publications(['ciberseguridad'])
        self.assertEqual(result, [])

    @mock.patch('src.scrapers.norm_monitor.requests.get')
    def test_new_and_unchanged(self, mock_get):
        mock_get.return_value = _FakeResponse()
        monitor = NormMonitor(norms=[self._norm()])

        first = monitor.fetch_publications(['medio_ambiente'])
        self.assertEqual(len(first), 1)
        self.assertTrue(first[0]['is_new'])
        self.assertFalse(first[0]['changed'])

        # Segunda pasada con mismo contenido: no debe marcar cambio
        monitor2 = NormMonitor(norms=[self._norm()])
        second = monitor2.fetch_publications(['medio_ambiente'])
        self.assertFalse(second[0]['is_new'])
        self.assertFalse(second[0]['changed'])

    @mock.patch('src.scrapers.norm_monitor.requests.get')
    def test_change_detected(self, mock_get):
        mock_get.return_value = _FakeResponse(text='version 1')
        NormMonitor(norms=[self._norm()]).fetch_publications(['medio_ambiente'])

        mock_get.return_value = _FakeResponse(text='version 2 distinta')
        result = NormMonitor(norms=[self._norm()]).fetch_publications(['medio_ambiente'])
        self.assertTrue(result[0]['changed'])

    @mock.patch('src.scrapers.norm_monitor.requests.get')
    def test_whitespace_not_a_change(self, mock_get):
        mock_get.return_value = _FakeResponse(text='hola   mundo')
        NormMonitor(norms=[self._norm()]).fetch_publications(['medio_ambiente'])

        mock_get.return_value = _FakeResponse(text='hola mundo')
        result = NormMonitor(norms=[self._norm()]).fetch_publications(['medio_ambiente'])
        self.assertFalse(result[0]['changed'])

    @mock.patch('src.scrapers.norm_monitor.requests.get')
    def test_unsafe_url_skipped(self, mock_get):
        monitor = NormMonitor(norms=[self._norm('ftp://example.com/file')])
        result = monitor.fetch_publications(['medio_ambiente'])
        self.assertEqual(result, [])
        mock_get.assert_not_called()


if __name__ == '__main__':
    unittest.main()
