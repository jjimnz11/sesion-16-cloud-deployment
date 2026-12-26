"""Construyo, pruebo y apago exclusivamente los contenedores de esta práctica."""
import json
from pathlib import Path
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'evidencias'
OUT.mkdir(exist_ok=True)
NAME = 'sesion16-pedidos-verificacion'
IMAGE = 'sesion16-pedidos:1.0'


def docker(*args):
    result = subprocess.run(['docker', *args], cwd=ROOT, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout + result.stderr


def get(path):
    try:
        with urlopen('http://127.0.0.1:18016' + path, timeout=5) as response:
            return response.status, response.read().decode()
    except HTTPError as error:
        return error.code, error.read().decode()


def main():
    report = {'fecha_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'entorno': 'Docker local linux/amd64', 'pruebas': []}
    build = docker('build', '--platform', 'linux/amd64', '--progress=plain', '-t', IMAGE, '.')
    (OUT / '01-build.txt').write_text(build)
    report['imagen'] = json.loads(docker('image', 'inspect', IMAGE))[0]['Id']
    unit = docker('run', '--rm', '--platform', 'linux/amd64', '--network', 'none',
                  '--mount', f'type=bind,src={ROOT / "tests"},dst=/tests,readonly',
                  IMAGE, 'python', '-m', 'unittest', 'discover', '-s', '/tests', '-v')
    (OUT / '02-tests.txt').write_text(unit)
    docker('run', '-d', '--name', NAME, '--platform', 'linux/amd64', '--read-only',
           '--tmpfs', '/tmp:rw,noexec,nosuid,size=32m', '--cap-drop', 'ALL',
           '--security-opt', 'no-new-privileges', '-e', 'PORT=10000',
           '-p', '127.0.0.1:18016:10000', IMAGE)
    try:
        for attempt in range(45):
            try:
                if get('/salud')[0] == 200:
                    break
            except (URLError, ConnectionError, TimeoutError):
                pass
            time.sleep(1)
        else:
            raise RuntimeError('El contenedor no responde.')
        for path, expected in [('/', 200), ('/salud', 200), ('/api/pedidos/1234', 200),
                               ('/api/pedidos/5678', 200), ('/api/pedidos/9999', 404),
                               ('/api/pedidos/abc', 400), ('/static/app.js', 200),
                               ('/static/style.css', 200)]:
            status, body = get(path)
            assert status == expected, (path, status, expected)
            if path == '/api/pedidos/1234':
                assert json.loads(body)['estado'] == 'Enviado'
            if path == '/salud':
                assert json.loads(body)['estado'] == 'ok'
            report['pruebas'].append({'ruta': path, 'estado_http': status, 'correcto': True,
                                      'respuesta': json.loads(body) if path.startswith(('/salud', '/api/')) else 'Contenido recibido'})
        uid = docker('exec', NAME, 'id', '-u').strip()
        assert uid == '10001', uid
        report['uid'] = uid
        for attempt in range(45):
            state = json.loads(docker('inspect', NAME))[0]['State']
            if state['Health']['Status'] == 'healthy':
                break
            time.sleep(1)
        assert state['Health']['Status'] == 'healthy', state
        report['healthcheck'] = 'healthy'
        (OUT / '03-http-local.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
    finally:
        (OUT / '04-logs-contenedor.txt').write_text(docker('logs', NAME))
        docker('stop', NAME)
        state = json.loads(docker('inspect', NAME))[0]['State']
        assert not state['Running']
        (OUT / '05-apagado-local.json').write_text(json.dumps({
            'contenedor': NAME, 'Running': state['Running'], 'Status': state['Status'],
            'ExitCode': state['ExitCode'], 'FinishedAt': state['FinishedAt'],
            'alcance': 'Solo el contenedor local de esta práctica. No acredita un despliegue online.'
        }, indent=2, ensure_ascii=False))
        docker('rm', NAME)
    print('Imagen construida. 7 tests y 8 comprobaciones HTTP correctos. UID 10001. Healthcheck healthy. Contenedor detenido y eliminado.')


if __name__ == '__main__':
    main()
