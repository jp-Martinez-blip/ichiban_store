/* js/carrito.js - carrito de compras guardado en el navegador */
/* Es solo para mostrar el carrito. El total y el stock se VUELVEN a calcular en el servidor al pagar. */

const CLAVE_CARRITO = 'ichiban_carrito';

// Lee el carrito guardado (solo productos que existen y cantidades validas)
function leerCarrito() {
  try {
    const guardado = JSON.parse(localStorage.getItem(CLAVE_CARRITO));
    if (!Array.isArray(guardado)) return [];

    return guardado.filter((linea) =>
      Number.isInteger(linea.id) &&
      Number.isInteger(linea.cantidad) &&
      linea.cantidad > 0 &&
      buscarProducto(linea.id)
    );
  } catch (error) {
    // Si el navegador no permite guardar datos, el carrito queda vacio
    return [];
  }
}

// Guarda el carrito y actualiza el numero de la barra
function guardarCarrito(carrito) {
  try {
    localStorage.setItem(CLAVE_CARRITO, JSON.stringify(carrito));
  } catch (error) {
    // Sin almacenamiento disponible: no se guarda
  }
  actualizarContadorCarrito();
}

// Agrega unidades de un producto (sin pasar del stock)
function agregarAlCarrito(id, cantidad) {
  const producto = buscarProducto(id);
  if (!producto || producto.stock < 1) return false;

  const carrito = leerCarrito();
  const linea = carrito.find((item) => item.id === producto.id);
  const actual = linea ? linea.cantidad : 0;
  const nueva = Math.min(actual + cantidad, producto.stock, 999);

  if (linea) {
    linea.cantidad = nueva;
  } else {
    carrito.push({ id: producto.id, cantidad: nueva });
  }

  guardarCarrito(carrito);
  return true;
}

// Cambia la cantidad de un producto del carrito
function cambiarCantidad(id, cantidad) {
  const producto = buscarProducto(id);
  const carrito = leerCarrito();
  const linea = carrito.find((item) => item.id === Number(id));
  if (!producto || !linea) return;

  // Entre 1 y el stock disponible
  const valida = Number.isInteger(cantidad) ? cantidad : 1;
  linea.cantidad = Math.max(1, Math.min(valida, producto.stock, 999));
  guardarCarrito(carrito);
}

// Quita un producto del carrito
function quitarDelCarrito(id) {
  guardarCarrito(leerCarrito().filter((item) => item.id !== Number(id)));
}

// Suma el total del carrito
function totalCarrito() {
  return leerCarrito().reduce((suma, linea) => suma + buscarProducto(linea.id).precio * linea.cantidad, 0);
}

// Muestra en la barra cuantas unidades hay en el carrito
function actualizarContadorCarrito() {
  const contador = document.getElementById('contador-carrito');
  if (!contador) return;

  const unidades = leerCarrito().reduce((suma, linea) => suma + linea.cantidad, 0);
  contador.textContent = unidades;
}
