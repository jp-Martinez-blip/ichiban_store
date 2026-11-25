document.addEventListener('click', (evento) => {
  const boton = evento.target.closest('[data-menu]');
  if (!boton) return;

  const abierto = boton.getAttribute('aria-expanded') === 'true';
  boton.setAttribute('aria-expanded', String(!abierto));
  boton.setAttribute('aria-label', abierto ? 'Abrir menú' : 'Cerrar menú');
  boton.closest('.topbar').classList.toggle('abierto', !abierto);
});
