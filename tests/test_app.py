import os
import sys
import unittest

# Permitir importar el modulo web/app.py
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web'))


class TestApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import app as web_app
        cls.web_app = web_app
        web_app.app.config['TESTING'] = True
        cls.client = web_app.app.test_client()

    def test_dashboard(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)

    def test_estado_scraping_json(self):
        resp = self.client.get('/estado-scraping')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('running', data)
        self.assertIn('last_result', data)

    def test_ejecutar_post_requires_ajax(self):
        resp = self.client.post('/ejecutar')
        self.assertEqual(resp.status_code, 403)

    def test_exportar_without_credentials(self):
        # Sin EXPORT_USER/EXPORT_PASS configuradas -> 503; con ellas pero sin
        # cabecera auth -> 401. Aceptamos ambos como "acceso denegado".
        resp = self.client.get('/exportar')
        self.assertIn(resp.status_code, (401, 503))


if __name__ == '__main__':
    unittest.main()
