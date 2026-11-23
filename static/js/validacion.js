/* js/validacion.js - validacion del lado del cliente */
/* IMPORTANTE: solo mejora la experiencia. La seguridad real se valida en el servidor. */

// Reglas por nombre de campo: expresion + mensaje de error
const reglas = {
  username:   { patron: /^[a-zA-Z0-9]{3,20}$/, mensaje: '3 a 20 caracteres, solo letras y números' },
  email:      { patron: /^[^\s@]+@[^\s@]+\.[^\s@]+$/, mensaje: 'Ingresa un correo válido' },
  password:   { patron: /^.{8,}$/, mensaje: 'Mínimo 8 caracteres' },
  comentario: { patron: /^.{1,500}$/s, mensaje: 'Escribe un comentario (máximo 500 caracteres)' },
  mensaje:    { patron: /^.{1,1000}$/s, mensaje: 'Escribe un mensaje (máximo 1000 caracteres)' },
  cantidad:   { patron: /^[1-9][0-9]{0,2}$/, mensaje: 'Cantidad entre 1 y 999' },
};

// Muestra u oculta el error de un campo
function mostrarError(campo, mensaje) {
  const zonaError = document.querySelector(`[data-error-para="${campo.name}"]`);
  if (zonaError) zonaError.textContent = mensaje;
}

// Revisa un campo segun su regla; devuelve true si es valido
function validarCampo(campo) {
  const regla = reglas[campo.name];
  if (!regla) return true;

  const valido = regla.patron.test(campo.value);
  mostrarError(campo, valido ? '' : regla.mensaje);
  return valido;
}

// Mientras escribe: revisa el campo que cambio
// (se escucha en todo el documento para incluir formularios cargados despues)
document.addEventListener('input', (e) => {
  if (e.target.closest('form[data-validar]')) validarCampo(e.target);
});

// Al enviar: revisa todos los campos del formulario
document.addEventListener('submit', (e) => {
  const formulario = e.target.closest('form[data-validar]');
  if (!formulario) return;

  e.preventDefault();

  const campos = [...formulario.querySelectorAll('input, textarea')];
  const todoValido = campos.map(validarCampo).every(Boolean);

  // Si todo es valido, avisa a la pagina con un evento propio.
  // TODO: cuando el servidor este listo, aqui se envian los datos con fetch()
  if (todoValido) {
    formulario.dispatchEvent(new CustomEvent('formulario-valido', { bubbles: true }));
  }
});
