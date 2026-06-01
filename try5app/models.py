from django.contrib.auth.models import AbstractUser
from django.db import models

class Type(models.Model):
    name = models.CharField()

class Producer(models.Model):
    name = models.CharField()

class Manufacturer(models.Model):
    name = models.CharField()

class Category(models.Model):
    name = models.CharField()

class Address(models.Model):
    name = models.CharField()

class Status(models.Model):
    name = models.CharField()

class CustomUser(AbstractUser):
    fio = models.CharField()

class Product(models.Model):
    article = models.CharField()
    unit = models.CharField()
    price = models.DecimalField(decimal_places=2, max_digits=10)
    type = models.ForeignKey(Type, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE)
    producer = models.ForeignKey(Producer, on_delete=models.CASCADE)
    description = models.TextField(default='')
    discount = models.IntegerField()
    amount = models.IntegerField()
    image = models.ImageField()

    def calculate_discount(self):
        if self.discount > 0:
            return self.price * (100 - self.discount) / 100

class Order(models.Model):
    date_order = models.DateField()
    date_deliver = models.DateField()
    address = models.ForeignKey(Address, on_delete=models.CASCADE, default='')
    client = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    status = models.ForeignKey(Status, on_delete=models.CASCADE)
    code = models.IntegerField()

class ProductOrder(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.IntegerField()