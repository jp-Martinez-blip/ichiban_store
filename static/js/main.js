/* js/main.js - arranque del sitio y carga de componentes */

// Carpeta base segun la profundidad de la pagina (ver data-base en <body>)
// index.html -> "."   |   pages/ -> ".."   |   pages/admin/ -> "../.."
const base = document.body.dataset.base || '.';

// Obtiene el HTML de un componente
async function obtenerComponente(archivo) {
  // Con doble clic (file://) el navegador bloquea fetch: se usa directo la copia de respaldo
  if (location.protocol === 'file:') return COMPONENTES_RESPALDO[archivo] || '';

  try {
    // Camino normal: pide el archivo a components/ (funciona con servidor)
    const respuesta = await fetch(`${base}/components/${archivo}`);
    if (!respuesta.ok) throw new Error('No encontrado');
    return await respuesta.text();
  } catch (error) {
    // Si falla por otra razon, tambien se usa la copia de respaldo
    return COMPONENTES_RESPALDO[archivo] || '';
  }
}

// Carga un componente HTML dentro de un contenedor de la pagina
async function cargarComponente(idContenedor, archivo) {

  // Si la pagina no tiene ese contenedor, no hace nada
  const contenedor = document.getElementById(idContenedor);
  if (!contenedor) return;

  // Es contenido propio del proyecto, no escrito por el usuario
  contenedor.innerHTML = await obtenerComponente(archivo);

  // Ajusta los enlaces para que funcionen desde cualquier carpeta
  contenedor.querySelectorAll('[data-ruta]').forEach((enlace) => {
    enlace.setAttribute('href', `${base}/${enlace.dataset.ruta}`);
  });

  // Ajusta el destino de los formularios (el buscador)
  contenedor.querySelectorAll('form[data-accion]').forEach((formulario) => {
    formulario.setAttribute('action', `${base}/${formulario.dataset.accion}`);
  });
}

// Marca en el menu la seccion en la que estas
function marcarMenuActivo() {
  const ruta = location.pathname;
  const consulta = location.search;

  document.querySelectorAll('.menu a').forEach((enlace) => {
    const [destino, parametros] = enlace.dataset.ruta.split('?');
    const mismaPagina = ruta.endsWith('/' + destino);
    const mismosParametros = (parametros || '') === consulta.replace('?', '');
    enlace.classList.toggle('activo', mismaPagina && mismosParametros);
  });
}

// Al abrir la pagina se cargan la barra y el pie
async function iniciarSitio() {
  await cargarComponente('navbar', 'navbar.html');
  await cargarComponente('footer', 'footer.html');

  // Cuando la barra ya existe: contador del carrito y menu activo
  actualizarContadorCarrito();
  marcarMenuActivo();
}

iniciarSitio();

// Solo la pagina de producto tiene este contenedor
cargarComponente('resenas', 'resenas.html');

// Boton de menu en celulares
document.addEventListener('click', (e) => {
  const boton = e.target.closest('[data-menu]');
  if (boton) boton.closest('.topbar').classList.toggle('abierto');
});
