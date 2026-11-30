import unittest
from unittest import mock

from src.scrapers.alerts_monitor import AlertsMonitor


class _FakeResponse:
    def __init__(self, status_code=200, url='https://x'):
        self.status_code = status_code
        self.url = url


def _cfg(url='https://example.com'):
    return {
        'entity': 'AEPD', 'name': 'Test', 'description': 'desc',
        'url': url, 'category': 'privacidad',
    }


class TestAlertsMonitor(unittest.TestCase):

    @mock.patch('src.scrapers.alerts_monitor.requests.get')
    def test_activo(self, mock_get):
        mock_get.return_value = _FakeResponse(200)
        result = AlertsMonitor([_cfg()]).fetch_alerts()
        self.assertEqual(result[0]['status'], 'Activo')

    @mock.patch('src.scrapers.alerts_monitor.requests.get')
    def test_404(self, mock_get):
        mock_get.return_value = _FakeResponse(404)
        result = AlertsMonitor([_cfg()]).fetch_alerts()
        self.assertIn('404', result[0]['status'])

    @mock.patch('src.scrapers.alerts_monitor.requests.get')
    def test_other_error(self, mock_get):
        mock_get.return_value = _FakeResponse(500)
        result = AlertsMonitor([_cfg()]).fetch_alerts()
        self.assertIn('500', result[0]['status'])

    @mock.patch('src.scrapers.alerts_monitor.requests.get', side_effect=Exception('boom'))
    def test_connection_error(self, mock_get):
        result = AlertsMonitor([_cfg()]).fetch_alerts()
        self.assertEqual(result[0]['status'], 'Sin conexion')

    @mock.patch('src.scrapers.alerts_monitor.requests.get')
    def test_unsafe_url(self, mock_get):
        result = AlertsMonitor([_cfg('file:///etc/passwd')]).fetch_alerts()
        self.assertEqual(result[0]['status'], 'URL no valida')
        mock_get.assert_not_called()

    def test_empty_config(self):
        self.assertEqual(AlertsMonitor([]).fetch_alerts(), [])


if __name__ == '__main__':
    unittest.main()
