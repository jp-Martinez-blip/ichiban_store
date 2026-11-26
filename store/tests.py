from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import DetalleVenta, MensajeContacto, Producto, Resena, Venta

User = get_user_model()


class CatalogoTests(TestCase):
    def setUp(self):
        self.manga = Producto.objects.create(
            nombre="Manga Japonés",
            categoria=Producto.Categoria.MANGAS,
            precio=5000,
            stock=4,
        )
        Producto.objects.create(
            nombre="Figura de prueba",
            categoria=Producto.Categoria.FIGURAS,
            precio=9000,
            precio_anterior=10000,
            stock=0,
        )

    def test_inicio_redirige_al_catalogo(self):
        respuesta = self.client.get("/")

        self.assertRedirects(respuesta, reverse("store:catalogo"))

    def test_busqueda_ignora_mayusculas_y_tildes(self):
        respuesta = self.client.get(reverse("store:catalogo"), {"q": "japones"})

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(list(respuesta.context["productos"]), [self.manga])

    def test_filtros_de_categoria_oferta_y_stock(self):
        respuesta = self.client.get(
            reverse("store:catalogo"),
            {"categoria": "figuras", "oferta": "1", "solo_stock": "1"},
        )

        self.assertEqual(respuesta.status_code, 200)
        productos = list(respuesta.context["productos"])
        self.assertTrue(productos)
        self.assertTrue(all(producto.stock > 0 for producto in productos))
        self.assertTrue(all(producto.precio_anterior is not None for producto in productos))

    def test_producto_inexistente_devuelve_404(self):
        respuesta = self.client.get(reverse("store:producto"), {"id": "no-es-un-id"})

        self.assertEqual(respuesta.status_code, 404)

    def test_detalle_muestra_producto_y_formulario_de_resena(self):
        respuesta = self.client.get(reverse("store:producto"), {"id": self.manga.pk})

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, self.manga.nombre)
        self.assertContains(respuesta, 'name="comentario"')
        self.assertContains(respuesta, 'name="csrfmiddlewaretoken"')

    def test_plantilla_del_catalogo_usa_datos_y_recursos_de_django(self):
        respuesta = self.client.get(reverse("store:catalogo"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "/static/css/styles.css")
        self.assertContains(respuesta, "Manga Japonés")
        self.assertContains(respuesta, 'name="csrfmiddlewaretoken"')
        self.assertContains(respuesta, "/static/js/menu.js")
        self.assertNotContains(respuesta, "productos-demo.js")


class CarritoTests(TestCase):
    def setUp(self):
        self.producto = Producto.objects.create(
            nombre="Figura limitada",
            categoria=Producto.Categoria.FIGURAS,
            precio=2500,
            stock=2,
        )

    def test_agregar_respeta_stock_y_total_se_calcula_desde_db(self):
        url = reverse("store:carrito")
        respuesta = self.client.post(
            url,
            {
                "accion": "agregar",
                "producto_id": self.producto.pk,
                "cantidad": 5,
            },
        )

        self.assertRedirects(respuesta, url)
        carrito = self.client.session["ichiban_carrito"]
        self.assertEqual(carrito, [{"id": self.producto.pk, "cantidad": 2}])

        respuesta = self.client.get(url)
        self.assertEqual(respuesta.context["total_carrito"], 5000)
        self.assertEqual(respuesta.context["filas_carrito"][0]["cantidad"], 2)

    def test_producto_que_quedo_sin_stock_se_elimina_del_carrito(self):
        session = self.client.session
        session["ichiban_carrito"] = [{"id": self.producto.pk, "cantidad": 1}]
        session.save()
        self.producto.stock = 0
        self.producto.save()

        respuesta = self.client.get(reverse("store:carrito"))

        self.assertEqual(respuesta.context["filas_carrito"], [])
        self.assertEqual(self.client.session["ichiban_carrito"], [])

    def test_tarjeta_de_producto_agrega_al_carrito_desde_el_catalogo(self):
        respuesta = self.client.post(
            reverse("store:carrito"),
            {
                "accion": "agregar",
                "producto_id": self.producto.pk,
                "cantidad": 1,
            },
        )

        self.assertRedirects(respuesta, reverse("store:carrito"))
        self.assertEqual(
            self.client.session["ichiban_carrito"],
            [{"id": self.producto.pk, "cantidad": 1}],
        )

    def test_comprar_exige_inicio_de_sesion_y_conserva_el_carrito(self):
        session = self.client.session
        session["ichiban_carrito"] = [{"id": self.producto.pk, "cantidad": 1}]
        session.save()

        respuesta_carrito = self.client.get(reverse("store:carrito"))
        self.assertContains(respuesta_carrito, "Ingresar para comprar")
        self.assertNotContains(respuesta_carrito, ">Comprar</button>")

        respuesta = self.client.post(
            reverse("store:carrito"),
            {"accion": "comprar"},
        )

        self.assertRedirects(
            respuesta,
            f"{reverse('store:login')}?next={reverse('store:carrito')}",
        )
        self.assertEqual(self.producto.stock, 2)
        self.assertEqual(Venta.objects.count(), 0)
        self.assertEqual(
            self.client.session["ichiban_carrito"],
            [{"id": self.producto.pk, "cantidad": 1}],
        )

        cliente = User.objects.create_user(username="comprador")
        self.client.force_login(cliente)
        respuesta_autenticado = self.client.get(reverse("store:carrito"))
        self.assertContains(respuesta_autenticado, ">Comprar</button>")

    def test_compra_registra_boleta_detalles_descuenta_stock_y_vacia_carrito(self):
        cliente = User.objects.create_user(
            username="comprador",
            email="comprador@example.com",
            password="ClaveSegura987!",
        )
        self.client.force_login(cliente)
        session = self.client.session
        session["ichiban_carrito"] = [{"id": self.producto.pk, "cantidad": 2}]
        session.save()

        respuesta = self.client.post(
            reverse("store:carrito"),
            {"accion": "comprar"},
        )

        venta = Venta.objects.get(cliente=cliente)
        detalle = venta.detalles.get()
        self.assertRedirects(
            respuesta,
            reverse("store:venta_detalle", args=[venta.pk]),
        )
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 0)
        self.assertEqual(venta.total, 5000)
        self.assertEqual(venta.numero_boleta, f"BOL-{venta.pk:06d}")
        self.assertEqual(detalle.nombre_producto, "Figura limitada")
        self.assertEqual(detalle.precio_unitario, 2500)
        self.assertEqual(detalle.cantidad, 2)
        self.assertEqual(detalle.subtotal, 5000)
        self.assertEqual(self.client.session["ichiban_carrito"], [])

        respuesta_boleta = self.client.get(
            reverse("store:venta_detalle", args=[venta.pk])
        )
        self.assertContains(respuesta_boleta, "¡Gracias por tu compra!")
        self.assertContains(respuesta_boleta, venta.numero_boleta)

        respuesta_historial = self.client.get(reverse("store:mis_compras"))
        self.assertContains(respuesta_historial, venta.numero_boleta)

    def test_compra_con_stock_insuficiente_no_crea_venta_ni_descontara_stock(self):
        segundo_producto = Producto.objects.create(
            nombre="Manga escaso",
            categoria=Producto.Categoria.MANGAS,
            precio=4000,
            stock=1,
        )
        cliente = User.objects.create_user(username="comprador")
        self.client.force_login(cliente)
        session = self.client.session
        session["ichiban_carrito"] = [
            {"id": self.producto.pk, "cantidad": 1},
            {"id": segundo_producto.pk, "cantidad": 2},
        ]
        session.save()

        respuesta = self.client.post(
            reverse("store:carrito"),
            {"accion": "comprar"},
        )

        self.assertRedirects(respuesta, reverse("store:carrito"))
        self.producto.refresh_from_db()
        segundo_producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 2)
        self.assertEqual(segundo_producto.stock, 1)
        self.assertEqual(Venta.objects.count(), 0)
        self.assertEqual(DetalleVenta.objects.count(), 0)

    def test_borrar_producto_no_elimina_su_informacion_historica_de_boleta(self):
        cliente = User.objects.create_user(username="comprador")
        venta = Venta.objects.create(
            cliente=cliente,
            cliente_nombre="comprador",
            cliente_email="",
            total=2500,
        )
        detalle = DetalleVenta.objects.create(
            venta=venta,
            producto=self.producto,
            nombre_producto=self.producto.nombre,
            precio_unitario=self.producto.precio,
            cantidad=1,
        )

        self.producto.delete()

        detalle.refresh_from_db()
        self.assertIsNone(detalle.producto)
        self.assertEqual(detalle.nombre_producto, "Figura limitada")
        self.assertEqual(detalle.subtotal, 2500)


class FormulariosTests(TestCase):
    def test_registro_crea_y_autentica_usuario(self):
        respuesta = self.client.post(
            reverse("store:registro"),
            {
                "username": "cliente123",
                "email": "cliente@example.com",
                "password1": "UnaclaveSegura987!",
                "password2": "UnaclaveSegura987!",
            },
        )

        self.assertRedirects(respuesta, reverse("store:catalogo"))
        self.assertTrue(User.objects.filter(username="cliente123").exists())
        self.assertTrue(respuesta.wsgi_request.user.is_authenticated)

    def test_login_acepta_el_correo_del_formulario_actual(self):
        User.objects.create_user(
            username="cliente123",
            email="cliente@example.com",
            password="UnaclaveSegura987!",
        )

        respuesta = self.client.post(
            reverse("store:login"),
            {"email": "cliente@example.com", "password": "UnaclaveSegura987!"},
        )

        self.assertRedirects(respuesta, reverse("store:catalogo"))
        self.assertTrue(respuesta.wsgi_request.user.is_authenticated)

    def test_login_respeta_siguiente_ruta_local_y_rechaza_destino_externo(self):
        User.objects.create_user(
            username="cliente123",
            email="cliente@example.com",
            password="UnaclaveSegura987!",
        )
        credenciales = {
            "email": "cliente@example.com",
            "password": "UnaclaveSegura987!",
        }

        respuesta_local = self.client.post(
            reverse("store:login") + "?next=/pages/perfil.html",
            {**credenciales, "next": "/pages/perfil.html"},
        )
        self.assertRedirects(respuesta_local, reverse("store:perfil"))

        self.client.logout()
        respuesta_externa = self.client.post(
            reverse("store:login"),
            {**credenciales, "next": "https://example.com/"},
        )
        self.assertRedirects(respuesta_externa, reverse("store:catalogo"))

    def test_contacto_y_resena_se_guardan_con_validacion_de_servidor(self):
        producto = Producto.objects.create(
            nombre="Manga",
            categoria=Producto.Categoria.MANGAS,
            precio=4000,
            stock=1,
        )
        respuesta_contacto = self.client.post(
            reverse("store:contacto"),
            {"email": "persona@example.com", "mensaje": "Consulta de stock"},
        )
        respuesta_resena = self.client.post(
            reverse("store:producto"),
            {"id": producto.pk, "comentario": "Muy bueno"},
        )

        self.assertRedirects(respuesta_contacto, reverse("store:contacto"))
        self.assertEqual(MensajeContacto.objects.count(), 1)
        self.assertRedirects(
            respuesta_resena,
            f"{reverse('store:producto')}?id={producto.pk}",
        )
        self.assertEqual(Resena.objects.count(), 1)


class AdministracionTests(TestCase):
    def test_panel_requiere_usuario_staff(self):
        url = reverse("store:admin_panel")
        respuesta_anonima = self.client.get(url)
        self.assertRedirects(
            respuesta_anonima,
            f"{reverse('store:login')}?next={url}",
        )

        usuario = User.objects.create_user(username="cliente", password="clave12345")
        self.client.force_login(usuario)
        respuesta_cliente = self.client.get(url)
        self.assertEqual(respuesta_cliente.status_code, 403)

    def test_reportes_agregan_valor_de_inventario(self):
        Producto.objects.create(
            nombre="Figura",
            categoria=Producto.Categoria.FIGURAS,
            precio=3000,
            stock=2,
        )
        administrador = User.objects.create_user(
            username="admin",
            password="clave12345",
            is_staff=True,
        )
        self.client.force_login(administrador)

        respuesta = self.client.get(reverse("store:admin_reportes"))

        self.assertEqual(respuesta.status_code, 200)
        valor_esperado = sum(
            producto.stock * producto.precio for producto in Producto.objects.all()
        )
        self.assertEqual(respuesta.context["valor_total"], valor_esperado)

    def test_staff_puede_crear_editar_y_eliminar_producto(self):
        administrador = User.objects.create_user(
            username="admin",
            password="clave12345",
            is_staff=True,
        )
        self.client.force_login(administrador)

        respuesta_crear = self.client.post(
            reverse("store:admin_producto_crear"),
            {
                "nombre": "Manga nuevo",
                "categoria": Producto.Categoria.MANGAS,
                "precio": 5000,
                "precio_anterior": "",
                "stock": 4,
                "descripcion": "Edición de prueba",
            },
        )
        producto = Producto.objects.get(nombre="Manga nuevo")
        self.assertRedirects(respuesta_crear, reverse("store:admin_productos"))

        respuesta_editar = self.client.post(
            reverse("store:admin_producto_editar", args=[producto.pk]),
            {
                "nombre": "Manga actualizado",
                "categoria": Producto.Categoria.MANGAS,
                "precio": 6000,
                "precio_anterior": 7000,
                "stock": 3,
                "descripcion": "Descripción actualizada",
            },
        )
        producto.refresh_from_db()
        self.assertRedirects(respuesta_editar, reverse("store:admin_productos"))
        self.assertEqual(producto.nombre, "Manga actualizado")
        self.assertEqual(producto.precio_anterior, 7000)

        url_eliminar = reverse("store:admin_producto_eliminar", args=[producto.pk])
        self.assertEqual(self.client.get(url_eliminar).status_code, 200)
        respuesta_eliminar = self.client.post(url_eliminar, {"confirmar": "si"})
        self.assertRedirects(respuesta_eliminar, reverse("store:admin_productos"))
        self.assertFalse(Producto.objects.filter(pk=producto.pk).exists())

    def test_usuario_no_staff_no_puede_usar_acciones_crud(self):
        usuario = User.objects.create_user(username="cliente", password="clave12345")
        producto = Producto.objects.create(
            nombre="Figura",
            categoria=Producto.Categoria.FIGURAS,
            precio=3000,
            stock=2,
        )
        self.client.force_login(usuario)

        rutas = (
            reverse("store:admin_producto_crear"),
            reverse("store:admin_producto_editar", args=[producto.pk]),
            reverse("store:admin_producto_eliminar", args=[producto.pk]),
        )
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                respuesta = self.client.get(ruta)
                self.assertEqual(respuesta.status_code, 403)

        respuesta = self.client.post(
            reverse("store:admin_producto_eliminar", args=[producto.pk]),
            {"confirmar": "si"},
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Producto.objects.filter(pk=producto.pk).exists())

    def test_paginas_administrativas_renderizan_datos_desde_django(self):
        producto = Producto.objects.create(
            nombre="Figura de administración",
            categoria=Producto.Categoria.FIGURAS,
            precio=3000,
            stock=2,
        )
        administrador = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="ClaveSegura987!",
        )
        self.client.force_login(administrador)

        rutas = (
            ("store:admin_panel", "Panel de administración"),
            ("store:admin_productos", producto.nombre),
            ("store:admin_inventario", producto.nombre),
            ("store:admin_reportes", "Valor del inventario"),
            ("store:admin_usuarios", "admin@example.com"),
            ("store:admin_ventas", "Aún no hay ventas registradas"),
        )
        for nombre_ruta, contenido in rutas:
            with self.subTest(ruta=nombre_ruta):
                respuesta = self.client.get(reverse(nombre_ruta))
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, contenido)

    def test_ventas_administra_muestra_boletas_y_detalles(self):
        cliente = User.objects.create_user(username="comprador")
        venta = Venta.objects.create(
            cliente=cliente,
            cliente_nombre="comprador",
            cliente_email="comprador@example.com",
            total=5000,
        )
        DetalleVenta.objects.create(
            venta=venta,
            nombre_producto="Manga de prueba",
            precio_unitario=2500,
            cantidad=2,
        )
        administrador = User.objects.create_user(
            username="admin",
            password="ClaveSegura987!",
            is_staff=True,
        )
        self.client.force_login(administrador)

        respuesta_ventas = self.client.get(reverse("store:admin_ventas"))
        respuesta_boleta = self.client.get(
            reverse("store:venta_detalle", args=[venta.pk])
        )

        self.assertContains(respuesta_ventas, venta.numero_boleta)
        self.assertContains(respuesta_ventas, "comprador@example.com")
        self.assertContains(respuesta_boleta, "Manga de prueba")


class VentaPrivacidadTests(TestCase):
    def test_cliente_solo_puede_ver_sus_propias_boletas(self):
        propietario = User.objects.create_user(username="propietario")
        otro_cliente = User.objects.create_user(username="otro")
        venta = Venta.objects.create(
            cliente=propietario,
            cliente_nombre="propietario",
            cliente_email="",
            total=1000,
        )
        url_boleta = reverse("store:venta_detalle", args=[venta.pk])

        self.client.force_login(otro_cliente)
        self.assertEqual(self.client.get(url_boleta).status_code, 403)

        self.client.force_login(propietario)
        self.assertEqual(self.client.get(url_boleta).status_code, 200)


class PaginasIntegradasTests(TestCase):
    def test_paginas_publicas_renderizan_plantillas_django(self):
        rutas = (
            "store:catalogo",
            "store:carrito",
            "store:contacto",
            "store:login",
            "store:registro",
        )
        for nombre_ruta in rutas:
            with self.subTest(ruta=nombre_ruta):
                respuesta = self.client.get(reverse(nombre_ruta))
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, "/static/css/variables.css")
                self.assertContains(respuesta, "Ichiban Store")
