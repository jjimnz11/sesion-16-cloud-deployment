import unittest
from app import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_interfaz_y_salud(self):
        self.assertIn(b'Consulta de pedidos', self.client.get('/').data)
        self.assertEqual(self.client.get('/salud').json['estado'], 'ok')

    def test_pedido_enviado(self):
        response = self.client.get('/api/pedidos/1234')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['estado'], 'Enviado')
        self.assertEqual(response.json['importe_eur'], 49.90)

    def test_pedido_en_preparacion(self):
        self.assertEqual(self.client.get('/api/pedidos/5678').json['estado'], 'En preparación')

    def test_inexistente(self):
        self.assertEqual(self.client.get('/api/pedidos/9999').status_code, 404)

    def test_entrada_invalida(self):
        for numero in ['abc', '12345', '12', '１２３４']:
            self.assertEqual(self.client.get('/api/pedidos/' + numero).status_code, 400)

    def test_cabeceras_y_trazabilidad(self):
        a = self.client.get('/salud')
        b = self.client.get('/salud')
        self.assertEqual(a.headers['X-Content-Type-Options'], 'nosniff')
        self.assertNotEqual(a.headers['X-Request-ID'], b.headers['X-Request-ID'])
        self.assertIn("script-src 'self'", a.headers['Content-Security-Policy'])

    def test_ruta_inexistente(self):
        self.assertEqual(self.client.get('/no-existe').status_code, 404)


if __name__ == '__main__':
    unittest.main()
