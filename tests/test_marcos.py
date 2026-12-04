import unittest

from src.config import (
    MARCOS, MARCOS_TRANSVERSALES, DEFAULT_CATEGORIES,
    marcos_de_norma, marcos_de_categoria, categorias_de_marco,
)


class TestMarcos(unittest.TestCase):

    def test_transversales_en_todas_las_categorias(self):
        for cat in DEFAULT_CATEGORIES:
            marcos = marcos_de_categoria(cat)
            for t in MARCOS_TRANSVERSALES:
                self.assertIn(t, marcos, f"{t} debe aplicar a {cat}")

    def test_medio_ambiente(self):
        self.assertEqual(
            marcos_de_categoria('medio_ambiente'),
            ['ISO9001', 'ISO14001', 'ISO42001'],
        )

    def test_ciberseguridad(self):
        m = marcos_de_categoria('ciberseguridad')
        for e in ('ISO27001', 'ENS', 'TISAX', 'ISO9001', 'ISO42001'):
            self.assertIn(e, m)

    def test_privacidad(self):
        m = marcos_de_categoria('privacidad')
        for e in ('RGPD', 'ISO27701', 'ISO9001', 'ISO42001'):
            self.assertIn(e, m)

    def test_override_explicito(self):
        norma = {'category': 'medio_ambiente', 'marcos': ['TISAX']}
        m = marcos_de_norma(norma)
        self.assertIn('TISAX', m)
        self.assertNotIn('ISO14001', m)  # el override reemplaza el mapeo de categoria
        # pero los transversales se siguen anadiendo
        self.assertIn('ISO9001', m)

    def test_sin_override_usa_categoria(self):
        norma = {'category': 'ciberseguridad'}
        self.assertEqual(marcos_de_norma(norma), marcos_de_categoria('ciberseguridad'))

    def test_categorias_de_marco_tematico(self):
        self.assertEqual(
            sorted(categorias_de_marco('ISO27001')),
            sorted(['ciberseguridad', 'seguridad_informacion']),
        )

    def test_categorias_de_marco_transversal(self):
        self.assertEqual(
            sorted(categorias_de_marco('ISO9001')),
            sorted(DEFAULT_CATEGORIES),
        )

    def test_orden_canonico(self):
        m = marcos_de_categoria('ciberseguridad')
        indices = [MARCOS.index(x) for x in m]
        self.assertEqual(indices, sorted(indices))


if __name__ == '__main__':
    unittest.main()
