"""Consulta de pedidos ficticios para practicar un despliegue en contenedor."""
import json
import logging
import re
import time
import uuid

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4096
logging.basicConfig(level=logging.INFO, format='%(message)s')
PEDIDOS = {
    '1234': {'estado': 'Enviado', 'transportista': 'SEUR', 'llegada': 'Jueves', 'importe_eur': 49.90},
    '5678': {'estado': 'En preparación', 'transportista': 'Pendiente', 'llegada': 'La próxima semana', 'importe_eur': 120.00},
}


@app.before_request
def iniciar_peticion():
    g.inicio = time.perf_counter()
    g.request_id = str(uuid.uuid4())


@app.after_request
def completar_peticion(response):
    response.headers['X-Request-ID'] = g.request_id
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Content-Security-Policy'] = "default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    response.headers['Cache-Control'] = 'no-store'
    app.logger.info(json.dumps({
        'request_id': g.request_id, 'method': request.method,
        'endpoint': request.endpoint, 'status': response.status_code,
        'duration_ms': round((time.perf_counter() - g.inicio) * 1000, 2),
    }))
    return response


@app.get('/')
def inicio():
    return render_template('index.html')


@app.get('/salud')
def salud():
    return jsonify(estado='ok', aplicacion='Consulta de pedidos', version='1.0.0')


@app.get('/api/pedidos/<numero>')
def consultar_pedido(numero):
    numero = numero.strip().lstrip('#')
    if not re.fullmatch(r'[0-9]{4}', numero):
        return jsonify(error='El número de pedido debe tener 4 cifras.'), 400
    if numero not in PEDIDOS:
        return jsonify(error='No he encontrado ese pedido. Prueba con 1234 o 5678.'), 404
    return jsonify(numero=numero, **PEDIDOS[numero])


@app.errorhandler(404)
def no_encontrado(error):
    return jsonify(error='La ruta solicitada no existe.'), 404
