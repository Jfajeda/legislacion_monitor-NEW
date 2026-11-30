import unittest

from src.notifier import Notifier


class TestNotifier(unittest.TestCase):

    def _pub(self, title='Norma', summary='resumen'):
        return {
            'source': 'ue_medio_ambiente', 'url': 'https://example.com/n',
            'title': title, 'category': 'medio_ambiente', 'date': '2025-01-01',
            'summary': summary,
        }

    def test_disabled_does_not_send(self):
        notifier = Notifier({'enabled': False})
        self.assertFalse(notifier.send_notification([self._pub()]))

    def test_nothing_to_notify(self):
        notifier = Notifier({'enabled': True, 'email': {}})
        self.assertFalse(notifier.send_notification([], []))

    def test_body_escapes_html(self):
        notifier = Notifier({'enabled': True})
        malicious = self._pub(title='<script>alert(1)</script>')
        body = notifier._format_email_body([malicious], [])
        self.assertNotIn('<script>alert(1)</script>', body)
        self.assertIn('&lt;script&gt;', body)

    def test_body_includes_changes_section(self):
        notifier = Notifier({'enabled': True})
        body = notifier._format_email_body([], [self._pub(title='Cambiada')])
        self.assertIn('Cambios detectados en normas existentes', body)
        self.assertIn('Cambiada', body)


if __name__ == '__main__':
    unittest.main()
