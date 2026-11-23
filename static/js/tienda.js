/* js/tienda.js - muestra productos, catalogo, detalle, carrito y tablas del panel */
/* Usa los datos de ejemplo de productos-demo.js; despues se reemplazan por la API. */
/* Todo el texto se escribe con textContent (nunca innerHTML) para evitar XSS. */

// ========== Ayudas generales ==========

const formatoPesos = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP', maximumFractionDigits: 0 });

const NOMBRE_CATEGORIA = { figuras: 'Figuras', mangas: 'Mangas', cartas: 'Cartas', refrescos: 'Refrescos' };
const GLIFO = { figuras: '像', mangas: '漫', cartas: '札', refrescos: '飲' };

// Crea un elemento con clase y texto
function crearElemento(etiqueta, clase, texto) {
  const elemento = document.createElement(etiqueta);
  if (clase) elemento.className = clase;
  if (texto !== undefined) elemento.textContent = texto;
  return elemento;
}

// Quita tildes y mayusculas para comparar textos
function normalizar(texto) {
  return String(texto).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
}

// Lee un parametro de la direccion (?categoria=figuras)
function parametro(nombre) {
  return new URLSearchParams(location.search).get(nombre);
}

// Porcentaje de descuento de un producto en oferta
function porcentajeDescuento(producto) {
  if (!producto.precioAnterior) return 0;
  return Math.round((1 - producto.precio / producto.precioAnterior) * 100);
}

// Texto y estilo segun el stock
function estadoStock(producto) {
  if (producto.stock === 0) return { texto: 'Agotado', clase: 'agotado' };
  if (producto.stock === 1) return { texto: 'Última unidad', clase: 'bajo' };
  if (producto.stock <= 3) return { texto: `Últimas ${producto.stock} unidades`, clase: 'bajo' };
  return { texto: 'En stock', clase: 'ok' };
}

// Crea el bloque de precio (actual y anterior)
function crearPrecio(producto) {
  const precio = crearElemento('p', 'precio');
  precio.appendChild(crearElemento('span', 'precio__actual', formatoPesos.format(producto.precio)));
  if (producto.precioAnterior) {
    precio.appendChild(crearElemento('span', 'precio__anterior', formatoPesos.format(producto.precioAnterior)));
  }
  return precio;
}

// ========== Tarjeta de producto ==========

function crearTarjeta(producto) {
  const tarjeta = crearElemento('article', 'producto');
  const direccion = `${base}/pages/producto.html?id=${producto.id}`;

  // Arte del producto con el color de su categoria
  const arte = crearElemento('a', `producto__arte arte--${producto.categoria}`);
  arte.href = direccion;
  arte.setAttribute('aria-label', producto.nombre);
  arte.appendChild(crearElemento('span', 'producto__glifo', GLIFO[producto.categoria]));

  // Insignias: oferta y estado del stock
  const insignias = crearElemento('div', 'producto__insignias');
  if (producto.precioAnterior) {
    insignias.appendChild(crearElemento('span', 'insignia insignia--oferta', `-${porcentajeDescuento(producto)}%`));
  }
  const stock = estadoStock(producto);
  if (stock.clase !== 'ok') {
    insignias.appendChild(crearElemento('span', `insignia insignia--${stock.clase}`, stock.texto));
  }
  arte.appendChild(insignias);
  tarjeta.appendChild(arte);

  // Cuerpo: categoria, nombre, precio y boton
  const cuerpo = crearElemento('div', 'producto__cuerpo');
  cuerpo.appendChild(crearElemento('p', 'producto__categoria', NOMBRE_CATEGORIA[producto.categoria]));

  const titulo = crearElemento('h3', 'producto__nombre');
  const enlace = crearElemento('a', '', producto.nombre);
  enlace.href = direccion;
  titulo.appendChild(enlace);
  cuerpo.appendChild(titulo);

  cuerpo.appendChild(crearPrecio(producto));

  const boton = crearElemento('button', 'boton boton--chico', producto.stock === 0 ? 'Sin stock' : 'Agregar al carrito');
  boton.type = 'button';
  boton.disabled = producto.stock === 0;
  boton.addEventListener('click', () => {
    if (agregarAlCarrito(producto.id, 1)) {
      boton.textContent = 'Agregado ✓';
      setTimeout(() => { boton.textContent = 'Agregar al carrito'; }, 1200);
    }
  });
  cuerpo.appendChild(boton);

  tarjeta.appendChild(cuerpo);
  return tarjeta;
}

// Dibuja una lista de productos dentro de un contenedor
function mostrarProductos(contenedor, lista, mensajeVacio) {
  if (!contenedor) return;
  contenedor.replaceChildren();

  if (lista.length === 0) {
    contenedor.appendChild(crearElemento('p', 'vacio', mensajeVacio));
    return;
  }
  lista.forEach((producto) => contenedor.appendChild(crearTarjeta(producto)));
}

// ========== Pagina de inicio ==========

function iniciarInicio() {
  const novedades = [...PRODUCTOS].sort((a, b) => b.id - a.id);

  // Ultimos productos, con pestanas por categoria
  const pintarNovedades = (categoria) => {
    const lista = novedades.filter((p) => categoria === 'todas' || p.categoria === categoria).slice(0, 8);
    mostrarProductos(document.getElementById('grilla-novedades'), lista, 'No hay productos en esta categoría.');
  };

  document.querySelectorAll('[data-filtro]').forEach((pestana) => {
    pestana.addEventListener('click', () => {
      document.querySelectorAll('[data-filtro]').forEach((otra) => otra.classList.remove('activa'));
      pestana.classList.add('activa');
      pintarNovedades(pestana.dataset.filtro);
    });
  });
  pintarNovedades('todas');

  // Ofertas activas
  mostrarProductos(
    document.getElementById('grilla-ofertas'),
    PRODUCTOS.filter((p) => p.precioAnterior),
    'No hay ofertas por ahora.'
  );

  // Ultimas unidades (stock bajo pero disponible)
  mostrarProductos(
    document.getElementById('grilla-ultimas'),
    PRODUCTOS.filter((p) => p.stock > 0 && p.stock <= 3),
    'No hay productos con pocas unidades.'
  );
}

// ========== Catalogo ==========

function iniciarCatalogo() {
  const estado = {
    categoria: NOMBRE_CATEGORIA[parametro('categoria')] ? parametro('categoria') : 'todas',
    oferta: parametro('oferta') === '1',
    texto: (parametro('q') || '').slice(0, 60),
    orden: 'novedad',
    soloStock: false,
  };

  const campoBuscar = document.getElementById('buscar-catalogo');
  const selectorOrden = document.getElementById('orden');
  const casillaStock = document.getElementById('solo-stock');
  campoBuscar.value = estado.texto;

  const pintar = () => {
    let lista = PRODUCTOS.filter((p) => {
      if (estado.categoria !== 'todas' && p.categoria !== estado.categoria) return false;
      if (estado.oferta && !p.precioAnterior) return false;
      if (estado.soloStock && p.stock === 0) return false;
      if (estado.texto && !normalizar(p.nombre + ' ' + NOMBRE_CATEGORIA[p.categoria]).includes(normalizar(estado.texto))) return false;
      return true;
    });

    // Orden
    if (estado.orden === 'precio-asc') lista.sort((a, b) => a.precio - b.precio);
    else if (estado.orden === 'precio-desc') lista.sort((a, b) => b.precio - a.precio);
    else lista.sort((a, b) => b.id - a.id);

    document.getElementById('resultados').textContent =
      lista.length === 1 ? '1 producto encontrado' : `${lista.length} productos encontrados`;
    mostrarProductos(document.getElementById('grilla-catalogo'), lista, 'No encontramos productos con esos filtros.');

    // Marca el filtro activo
    document.querySelectorAll('[data-categoria]').forEach((chip) => {
      const clave = chip.dataset.categoria;
      chip.classList.toggle('activo', clave === 'ofertas' ? estado.oferta : (!estado.oferta && clave === estado.categoria));
    });
  };

  // Chips de categoria
  document.querySelectorAll('[data-categoria]').forEach((chip) => {
    chip.addEventListener('click', () => {
      const clave = chip.dataset.categoria;
      estado.oferta = clave === 'ofertas';
      estado.categoria = clave === 'ofertas' ? 'todas' : clave;
      pintar();
    });
  });

  campoBuscar.addEventListener('input', () => { estado.texto = campoBuscar.value.slice(0, 60); pintar(); });
  selectorOrden.addEventListener('change', () => { estado.orden = selectorOrden.value; pintar(); });
  casillaStock.addEventListener('change', () => { estado.soloStock = casillaStock.checked; pintar(); });

  pintar();
}

// ========== Detalle de producto ==========

let productoActual = null;

function iniciarProducto() {
  productoActual = buscarProducto(parametro('id'));

  // Si no existe, se muestra un aviso
  if (!productoActual) {
    document.getElementById('producto-no-encontrado').hidden = false;
    return;
  }

  const producto = productoActual;
  document.title = `${producto.nombre} | Ichiban Store`;
  document.getElementById('detalle-producto').hidden = false;

  document.getElementById('detalle-arte').className = `detalle__arte arte--${producto.categoria}`;
  document.getElementById('detalle-glifo').textContent = GLIFO[producto.categoria];
  document.getElementById('detalle-categoria').textContent = NOMBRE_CATEGORIA[producto.categoria];
  document.getElementById('nombre-producto').textContent = producto.nombre;
  document.getElementById('detalle-descripcion').textContent = producto.descripcion;

  // Precio
  const zonaPrecio = document.getElementById('detalle-precio');
  zonaPrecio.replaceChildren(...crearPrecio(producto).childNodes);

  // Stock
  const stock = estadoStock(producto);
  const etiquetaStock = document.getElementById('detalle-stock');
  etiquetaStock.textContent = producto.stock > 0 ? `${stock.texto} (${producto.stock} disponibles)` : stock.texto;
  etiquetaStock.className = `stock stock--${stock.clase}`;

  // Sin stock: no se puede comprar
  if (producto.stock === 0) {
    document.getElementById('formulario-compra').hidden = true;
  }
}

// ========== Carrito ==========

function iniciarCarrito() {
  const cuerpo = document.getElementById('carrito-filas');

  const dibujar = () => {
    const carrito = leerCarrito();
    document.getElementById('carrito-vacio').hidden = carrito.length > 0;
    document.getElementById('carrito-contenido').hidden = carrito.length === 0;
    cuerpo.replaceChildren();

    carrito.forEach((linea) => {
      const producto = buscarProducto(linea.id);
      const fila = crearElemento('tr');

      // Nombre (con enlace al producto)
      const celdaNombre = crearElemento('td');
      const enlace = crearElemento('a', '', producto.nombre);
      enlace.href = `${base}/pages/producto.html?id=${producto.id}`;
      celdaNombre.appendChild(enlace);
      fila.appendChild(celdaNombre);

      // Precio unitario
      fila.appendChild(crearElemento('td', '', formatoPesos.format(producto.precio)));

      // Cantidad editable
      const celdaCantidad = crearElemento('td');
      const entrada = crearElemento('input');
      entrada.type = 'number';
      entrada.min = 1;
      entrada.max = producto.stock;
      entrada.value = linea.cantidad;
      entrada.dataset.id = producto.id;
      entrada.setAttribute('aria-label', `Cantidad de ${producto.nombre}`);
      celdaCantidad.appendChild(entrada);
      fila.appendChild(celdaCantidad);

      // Subtotal
      fila.appendChild(crearElemento('td', '', formatoPesos.format(producto.precio * linea.cantidad)));

      // Quitar
      const celdaQuitar = crearElemento('td');
      const quitar = crearElemento('button', 'boton boton--chico', 'Quitar');
      quitar.type = 'button';
      quitar.dataset.quitar = producto.id;
      celdaQuitar.appendChild(quitar);
      fila.appendChild(celdaQuitar);

      cuerpo.appendChild(fila);
    });

    document.getElementById('carrito-total').textContent = formatoPesos.format(totalCarrito());
  };

  cuerpo.addEventListener('change', (e) => {
    if (e.target.dataset.id) {
      cambiarCantidad(Number(e.target.dataset.id), parseInt(e.target.value, 10));
      dibujar();
    }
  });

  cuerpo.addEventListener('click', (e) => {
    if (e.target.dataset.quitar) {
      quitarDelCarrito(e.target.dataset.quitar);
      dibujar();
    }
  });

  dibujar();
}

// ========== Panel de administracion (datos de ejemplo) ==========

function crearEtiquetaEstado(producto) {
  const stock = estadoStock(producto);
  return crearElemento('span', `etiqueta-estado etiqueta-estado--${stock.clase}`, stock.texto);
}

function iniciarAdminPanel() {
  const unidades = PRODUCTOS.reduce((suma, p) => suma + p.stock, 0);
  document.getElementById('kpi-productos').textContent = PRODUCTOS.length;
  document.getElementById('kpi-unidades').textContent = unidades;
  document.getElementById('kpi-bajos').textContent = PRODUCTOS.filter((p) => p.stock > 0 && p.stock <= 3).length;
  document.getElementById('kpi-agotados').textContent = PRODUCTOS.filter((p) => p.stock === 0).length;
}

function iniciarAdminProductos() {
  const cuerpo = document.getElementById('tabla-admin-productos');

  PRODUCTOS.forEach((producto) => {
    const fila = crearElemento('tr');
    fila.appendChild(crearElemento('td', '', producto.nombre));
    fila.appendChild(crearElemento('td', '', NOMBRE_CATEGORIA[producto.categoria]));
    fila.appendChild(crearElemento('td', '', formatoPesos.format(producto.precio)));
    fila.appendChild(crearElemento('td', '', String(producto.stock)));

    // Acciones (se conectaran al servidor)
    const acciones = crearElemento('td');
    ['Editar', 'Eliminar'].forEach((texto) => {
      const boton = crearElemento('button', 'boton boton--chico', texto);
      boton.type = 'button';
      boton.disabled = true;
      boton.title = 'Disponible cuando el servidor esté conectado';
      acciones.appendChild(boton);
      acciones.appendChild(document.createTextNode(' '));
    });
    fila.appendChild(acciones);

    cuerpo.appendChild(fila);
  });
}

function iniciarAdminInventario() {
  const cuerpo = document.getElementById('tabla-inventario');

  PRODUCTOS.forEach((producto) => {
    const fila = crearElemento('tr');
    fila.appendChild(crearElemento('td', '', producto.nombre));
    fila.appendChild(crearElemento('td', '', String(producto.stock)));

    const celdaEstado = crearElemento('td');
    celdaEstado.appendChild(crearEtiquetaEstado(producto));
    fila.appendChild(celdaEstado);

    // Ajuste de stock (se conectara al servidor)
    const celdaAjuste = crearElemento('td');
    const entrada = crearElemento('input');
    entrada.type = 'number';
    entrada.min = 0;
    entrada.value = producto.stock;
    entrada.disabled = true;
    entrada.setAttribute('aria-label', `Nuevo stock de ${producto.nombre}`);
    celdaAjuste.appendChild(entrada);
    celdaAjuste.appendChild(document.createTextNode(' '));
    const boton = crearElemento('button', 'boton boton--chico', 'Guardar');
    boton.type = 'button';
    boton.disabled = true;
    boton.title = 'Disponible cuando el servidor esté conectado';
    celdaAjuste.appendChild(boton);
    fila.appendChild(celdaAjuste);

    cuerpo.appendChild(fila);
  });
}

function iniciarAdminReportes() {
  const cuerpo = document.getElementById('tabla-categorias');
  let valorTotal = 0;

  Object.keys(NOMBRE_CATEGORIA).forEach((clave) => {
    const lista = PRODUCTOS.filter((p) => p.categoria === clave);
    const unidades = lista.reduce((suma, p) => suma + p.stock, 0);
    const valor = lista.reduce((suma, p) => suma + p.stock * p.precio, 0);
    valorTotal += valor;

    const fila = crearElemento('tr');
    fila.appendChild(crearElemento('td', '', NOMBRE_CATEGORIA[clave]));
    fila.appendChild(crearElemento('td', '', String(lista.length)));
    fila.appendChild(crearElemento('td', '', String(unidades)));
    fila.appendChild(crearElemento('td', '', formatoPesos.format(valor)));
    cuerpo.appendChild(fila);
  });

  document.getElementById('kpi-valor').textContent = formatoPesos.format(valorTotal);
}

// ========== Formularios validos ==========

// Muestra un mensaje bajo el formulario
function mostrarEstado(formulario, mensaje) {
  let aviso = formulario.nextElementSibling;
  if (!aviso || !aviso.classList.contains('estado')) {
    aviso = crearElemento('p', 'aviso estado');
    formulario.insertAdjacentElement('afterend', aviso);
  }
  aviso.textContent = mensaje;
}

// validacion.js avisa con este evento cuando un formulario esta correcto
document.addEventListener('formulario-valido', (e) => {
  const formulario = e.target;
  const tipo = formulario.dataset.validar;

  // Resena: se agrega a la lista de forma segura
  if (tipo === 'resena') {
    const lista = document.getElementById('lista-resenas');
    const vacio = lista.querySelector('.sin-resenas');
    if (vacio) vacio.remove();
    agregarComentario(lista, formulario.elements.comentario.value);
    formulario.reset();
    return;
  }

  // Cantidad: se agrega al carrito sin pasar del stock
  if (tipo === 'cantidad' && productoActual) {
    const cantidad = Number(formulario.elements.cantidad.value);
    if (cantidad > productoActual.stock) {
      mostrarError(formulario.elements.cantidad, `Solo hay ${productoActual.stock} disponibles`);
      return;
    }
    agregarAlCarrito(productoActual.id, cantidad);
    mostrarEstado(formulario, 'Producto agregado al carrito.');
    return;
  }

  // Resto de formularios: pendientes de conectar con el servidor
  mostrarEstado(formulario, 'Datos válidos. Se enviarán al servidor cuando el backend esté conectado.');
});

// ========== Arranque segun la pagina ==========

const iniciadores = {
  'inicio': iniciarInicio,
  'catalogo': iniciarCatalogo,
  'producto': iniciarProducto,
  'carrito': iniciarCarrito,
  'admin-panel': iniciarAdminPanel,
  'admin-productos': iniciarAdminProductos,
  'admin-inventario': iniciarAdminInventario,
  'admin-reportes': iniciarAdminReportes,
};

const iniciarPagina = iniciadores[document.body.dataset.pagina];
if (iniciarPagina) iniciarPagina();
