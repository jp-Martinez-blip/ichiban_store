from django.db import models

# Create your models 
class Producto(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField()
    precio = models.IntegerField()
#