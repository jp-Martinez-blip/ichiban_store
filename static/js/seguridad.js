/* js/seguridad.js - mostrar texto del usuario sin riesgo de XSS */

// Muestra texto tal cual, sin interpretar HTML (opcion 1, la preferida)
function mostrarTexto(elemento, texto) {
  elemento.textContent = texto;
}

// Agrega un comentario o resena a una lista de forma segura
function agregarComentario(contenedor, texto) {

  // Crea el parrafo y le asigna el texto como texto plano
  const parrafo = document.createElement('p');
  parrafo.textContent = texto;

  // Lo agrega a la lista
  contenedor.appendChild(parrafo);
}

// Si algun dia se necesita HTML del usuario, se debe sanitizar:
//   element.innerHTML = DOMPurify.sanitize(userInput);
// (requiere incluir la libreria DOMPurify)
