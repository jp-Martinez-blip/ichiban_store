from django.db import migrations


PRODUCTOS_DEMO = [
    (1, "figuras", "Figura Guerrero Samurái 18 cm", 24990, 29990, 8, "Figura articulada de colección con base y detalles pintados a mano."),
    (2, "figuras", "Figura Maga Estelar Edición Especial", 34990, None, 3, "Edición especial en caja de presentación, ideal para vitrina."),
    (3, "figuras", "Mini figura Gacha Serie 1 (caja sorpresa)", 6990, None, 25, "Una mini figura al azar de la serie 1. ¡Colecciónalas todas!"),
    (4, "mangas", "Manga Aventura Pirata Vol. 1", 8990, None, 14, "Primer tomo de la serie de aventuras en alta mar."),
    (5, "mangas", "Manga Academia de Héroes Vol. 3", 8990, None, 0, "Tercer tomo de la serie escolar de acción. Reposición próximamente."),
    (6, "mangas", "Box Set Cazadores de Sombras (4 tomos)", 32990, 36990, 5, "Colección de cuatro tomos en estuche coleccionable."),
    (7, "cartas", "Sobre de cartas Edición Dragón", 3990, None, 40, "Sobre con cartas aleatorias de la edición Dragón."),
    (8, "cartas", "Mazo de inicio Estrategia Rival", 14990, None, 12, "Mazo listo para jugar, perfecto para empezar."),
    (9, "cartas", "Carta holográfica Rara · Dragón Celeste", 19990, None, 2, "Carta holográfica rara en excelente estado, con funda protectora."),
    (10, "refrescos", "Ramune sabor Original", 1990, None, 60, "Refresco japonés con canica en la botella. Sabor clásico."),
    (11, "refrescos", "Ramune sabor Melón", 1990, None, 45, "Refresco japonés con sabor a melón, dulce y burbujeante."),
    (12, "refrescos", "Pack 6 Ramune surtidos", 10990, 11940, 18, "Seis sabores distintos para probar y compartir."),
]


def cargar_productos_demo(apps, schema_editor):
    Producto = apps.get_model("store", "Producto")
    if Producto.objects.exists():
        return

    Producto.objects.bulk_create(
        [
            Producto(
                pk=pk,
                categoria=categoria,
                nombre=nombre,
                precio=precio,
                precio_anterior=precio_anterior,
                stock=stock,
                descripcion=descripcion,
            )
            for pk, categoria, nombre, precio, precio_anterior, stock, descripcion in PRODUCTOS_DEMO
        ]
    )


class Migration(migrations.Migration):
    dependencies = [
        ("store", "0002_mensajecontacto_alter_producto_options_and_more"),
    ]

    operations = [
        migrations.RunPython(cargar_productos_demo, migrations.RunPython.noop),
    ]
