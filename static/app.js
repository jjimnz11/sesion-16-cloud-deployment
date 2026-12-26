const form = document.querySelector('#consulta');
const numero = document.querySelector('#numero');
const resultado = document.querySelector('#resultado');
const consultar = document.querySelector('#consultar');
document.querySelector('#direccion').textContent = `Dirección de esta app: ${window.location.origin}`;

async function consultarPedido() {
  consultar.disabled = true;
  resultado.textContent = 'Consultando pedido…';
  try {
    const response = await fetch(`/api/pedidos/${encodeURIComponent(numero.value)}`, {signal: AbortSignal.timeout(15000)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'No he podido consultar el pedido.');
    resultado.replaceChildren();
    const head = document.createElement('div'); head.className = 'result-head';
    const title = document.createElement('h2'); title.textContent = `Pedido #${data.numero}`;
    const status = document.createElement('span'); status.className = 'status'; status.textContent = data.estado;
    head.append(title, status);
    const details = document.createElement('dl'); details.className = 'details';
    for (const [label, value] of [['Transportista', data.transportista], ['Entrega prevista', data.llegada], ['Importe', new Intl.NumberFormat('es-ES', {style:'currency', currency:'EUR'}).format(data.importe_eur)]]) {
      const box = document.createElement('div');
      const dt = document.createElement('dt'); dt.textContent = label;
      const dd = document.createElement('dd'); dd.textContent = value;
      box.append(dt, dd); details.append(box);
    }
    resultado.append(head, details);
  } catch (error) {
    const message = document.createElement('p'); message.className = 'error';
    message.textContent = error.name === 'TimeoutError' ? 'El servicio está tardando en responder. Vuelve a intentarlo.' : error.message;
    resultado.replaceChildren(message);
  } finally { consultar.disabled = false; }
}
form.addEventListener('submit', event => { event.preventDefault(); consultarPedido(); });
document.querySelectorAll('[data-numero]').forEach(button => button.addEventListener('click', () => {numero.value = button.dataset.numero; form.requestSubmit();}));
fetch('/salud', {signal: AbortSignal.timeout(15000)}).then(async response => {
  if (!response.ok || (await response.json()).estado !== 'ok') throw new Error();
  document.querySelector('#salud').textContent = '● Servicio operativo';
}).catch(() => {document.querySelector('#salud').textContent = 'Servicio no disponible';});
