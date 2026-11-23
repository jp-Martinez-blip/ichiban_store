/* js/productos-demo.js - productos de EJEMPLO para ver el diseno */
/* Cuando el servidor este conectado, estos datos se reemplazan por los de la API (GET /productos). */

const PRODUCTOS = [

  // ----- Figuras -----
  { id: 1,  categoria: 'figuras',   nombre: 'Figura Guerrero Samurái 18 cm',          precio: 24990, precioAnterior: 29990, stock: 8,
    descripcion: 'Figura articulada de colección con base y detalles pintados a mano.' },
  { id: 2,  categoria: 'figuras',   nombre: 'Figura Maga Estelar Edición Especial',   precio: 34990, precioAnterior: null,  stock: 3,
    descripcion: 'Edición especial en caja de presentación, ideal para vitrina.' },
  { id: 3,  categoria: 'figuras',   nombre: 'Mini figura Gacha Serie 1 (caja sorpresa)', precio: 6990, precioAnterior: null, stock: 25,
    descripcion: 'Una mini figura al azar de la serie 1. ¡Colecciónalas todas!' },

  // ----- Mangas -----
  { id: 4,  categoria: 'mangas',    nombre: 'Manga Aventura Pirata Vol. 1',           precio: 8990,  precioAnterior: null,  stock: 14,
    descripcion: 'Primer tomo de la serie de aventuras en alta mar.' },
  { id: 5,  categoria: 'mangas',    nombre: 'Manga Academia de Héroes Vol. 3',        precio: 8990,  precioAnterior: null,  stock: 0,
    descripcion: 'Tercer tomo de la serie escolar de acción. Reposición próximamente.' },
  { id: 6,  categoria: 'mangas',    nombre: 'Box Set Cazadores de Sombras (4 tomos)', precio: 32990, precioAnterior: 36990, stock: 5,
    descripcion: 'Colección de cuatro tomos en estuche coleccionable.' },

  // ----- Cartas -----
  { id: 7,  categoria: 'cartas',    nombre: 'Sobre de cartas Edición Dragón',         precio: 3990,  precioAnterior: null,  stock: 40,
    descripcion: 'Sobre con cartas aleatorias de la edición Dragón.' },
  { id: 8,  categoria: 'cartas',    nombre: 'Mazo de inicio Estrategia Rival',        precio: 14990, precioAnterior: null,  stock: 12,
    descripcion: 'Mazo listo para jugar, perfecto para empezar.' },
  { id: 9,  categoria: 'cartas',    nombre: 'Carta holográfica Rara · Dragón Celeste', precio: 19990, precioAnterior: null, stock: 2,
    descripcion: 'Carta holográfica rara en excelente estado, con funda protectora.' },

  // ----- Refrescos -----
  { id: 10, categoria: 'refrescos', nombre: 'Ramune sabor Original',                  precio: 1990,  precioAnterior: null,  stock: 60,
    descripcion: 'Refresco japonés con canica en la botella. Sabor clásico.' },
  { id: 11, categoria: 'refrescos', nombre: 'Ramune sabor Melón',                     precio: 1990,  precioAnterior: null,  stock: 45,
    descripcion: 'Refresco japonés con sabor a melón, dulce y burbujeante.' },
  { id: 12, categoria: 'refrescos', nombre: 'Pack 6 Ramune surtidos',                 precio: 10990, precioAnterior: 11940, stock: 18,
    descripcion: 'Seis sabores distintos para probar y compartir.' },
];

// Busca un producto por su ID (devuelve undefined si no existe)
function buscarProducto(id) {
  return PRODUCTOS.find((producto) => producto.id === Number(id));
}
