/* js/componentes-respaldo.js - copia de respaldo de los componentes */
/* Se usa SOLO cuando el sitio se abre con doble clic (file://), porque ahi el navegador */
/* bloquea fetch(). Con un servidor se usan los archivos de components/. */
/* IMPORTANTE: si cambias un componente en components/, cambialo tambien aqui. */

const COMPONENTES_RESPALDO = {

  // Copia de components/navbar.html
  'navbar.html': `
<!-- Barra superior reutilizable: logo, buscador, carrito y menu de categorias -->
<!-- data-ruta: main.js lo convierte en un enlace correcto desde cualquier carpeta -->
<div class="topbar">

  <!-- Franja de avisos -->
  <div class="topbar__aviso">Compra segura · Boleta con cada compra · Stock siempre actualizado</div>

  <div class="topbar__main contenedor">

    <!-- Boton de menu (solo se ve en celulares) -->
    <button class="topbar__menu" type="button" data-menu aria-label="Abrir menú">☰</button>

    <!-- Logo: vuelve al inicio -->
    <a href="#" data-ruta="index.html" class="logo" aria-label="Ichiban Store, inicio">
      <span class="logo__kanji">一番</span>
      <span class="logo__texto">Ichiban<small>Store</small></span>
    </a>

    <!-- Buscador: envia la busqueda al catalogo -->
    <form class="buscador" role="search" data-accion="pages/catalogo.html" method="get">
      <label for="buscar-menu" class="solo-lectores">Buscar productos</label>
      <input type="search" id="buscar-menu" name="q" placeholder="Busca figuras, mangas, cartas o refrescos" maxlength="60">
      <button type="submit">Buscar</button>
    </form>

    <!-- Ingresar y carrito -->
    <div class="acciones">
      <a href="#" data-ruta="pages/login.html" class="accion accion--texto">Ingresar</a>
      <a href="#" data-ruta="pages/carrito.html" class="accion">Carrito <span id="contador-carrito" class="contador">0</span></a>
    </div>

  </div>

  <!-- Menu de categorias y secciones -->
  <nav class="menu" aria-label="Menú principal">
    <ul>
      <li><a href="#" data-ruta="index.html">Inicio</a></li>
      <li><a href="#" data-ruta="pages/catalogo.html">Catálogo</a></li>
      <li><a href="#" data-ruta="pages/catalogo.html?categoria=figuras">Figuras</a></li>
      <li><a href="#" data-ruta="pages/catalogo.html?categoria=mangas">Mangas</a></li>
      <li><a href="#" data-ruta="pages/catalogo.html?categoria=cartas">Cartas</a></li>
      <li><a href="#" data-ruta="pages/catalogo.html?categoria=refrescos">Refrescos</a></li>
      <li><a href="#" data-ruta="pages/catalogo.html?oferta=1">Ofertas</a></li>
      <li><a href="#" data-ruta="pages/mis-compras.html">Mis compras</a></li>
      <li><a href="#" data-ruta="pages/perfil.html">Perfil</a></li>
      <li><a href="#" data-ruta="pages/contacto.html">Contacto</a></li>
    </ul>
  </nav>

</div>
`,

  // Copia de components/footer.html
  'footer.html': `
<!-- Pie de pagina reutilizable en todas las paginas -->
<div class="pie">

  <!-- Columnas de enlaces -->
  <div class="pie__columnas contenedor">

    <div class="pie__marca">
      <h4>Ichiban Store</h4>
      <p>Figuras, mangas, cartas y refrescos para fans del anime. Compra fácil, paga seguro y revisa tus boletas cuando quieras.</p>
    </div>

    <div>
      <h4>Tienda</h4>
      <ul>
        <li><a href="#" data-ruta="pages/catalogo.html">Catálogo</a></li>
        <li><a href="#" data-ruta="pages/catalogo.html?categoria=figuras">Figuras</a></li>
        <li><a href="#" data-ruta="pages/catalogo.html?categoria=mangas">Mangas</a></li>
        <li><a href="#" data-ruta="pages/catalogo.html?categoria=cartas">Cartas</a></li>
        <li><a href="#" data-ruta="pages/catalogo.html?categoria=refrescos">Refrescos</a></li>
      </ul>
    </div>

    <div>
      <h4>Mi cuenta</h4>
      <ul>
        <li><a href="#" data-ruta="pages/login.html">Ingresar</a></li>
        <li><a href="#" data-ruta="pages/registro.html">Crear cuenta</a></li>
        <li><a href="#" data-ruta="pages/perfil.html">Mi perfil</a></li>
        <li><a href="#" data-ruta="pages/mis-compras.html">Mis compras</a></li>
        <li><a href="#" data-ruta="pages/carrito.html">Carrito</a></li>
      </ul>
    </div>

    <div>
      <h4>Ayuda</h4>
      <ul>
        <li><a href="#" data-ruta="pages/contacto.html">Contacto</a></li>
      </ul>
    </div>

  </div>

  <!-- Derechos y nota academica -->
  <div class="pie__legal contenedor">
    <p>© 2026 Ichiban Store. Todos los derechos reservados.</p>
    <p>Proyecto académico · Taller de Diseño y Desarrollo de Soluciones · INACAP</p>
  </div>

</div>
`,

  // Copia de components/resenas.html
  'resenas.html': `
<!-- Seccion de resenas de un producto -->
<section class="resenas">
  <h2>Reseñas</h2>

  <!-- Lista donde se muestran las resenas (texto seguro, sin XSS) -->
  <div id="lista-resenas">
    <p class="sin-resenas">Aún no hay reseñas. ¡Sé el primero en opinar!</p>
  </div>

  <!-- Formulario para escribir una resena -->
  <form class="formulario" data-validar="resena" novalidate>

    <div class="campo">
      <label for="comentario">Tu comentario</label>
      <textarea id="comentario" name="comentario" rows="3" maxlength="500"></textarea>
      <span class="error" data-error-para="comentario"></span>
    </div>

    <button class="boton" type="submit">Publicar reseña</button>
  </form>
</section>
`,
};
