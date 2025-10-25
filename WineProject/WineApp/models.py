from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


class Login(AbstractUser):
    userType = models.CharField(max_length=100)
    viewPass = models.CharField(max_length=100, null=True)
    regDate = models.DateField(null=True)

    def __str__(self):
        return self.username


class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    phone = models.IntegerField()
    address = models.CharField(max_length=300)
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class Wine(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    year = models.IntegerField()
    fruit_type = models.CharField(max_length=100, null=True)
    quantity = models.IntegerField(null=True)
    description = models.TextField(blank=True)
    image = models.FileField()

    def __str__(self):
        return self.name


from django.db import models

class Cart(models.Model):
    uid = models.ForeignKey(User, on_delete=models.CASCADE)
    pid = models.ForeignKey(Wine, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.IntegerField()
    total_price = models.IntegerField(default=0)  # New field to store the total price
    date = models.DateField(auto_now=True, null=True)
    status = models.CharField(max_length=100, default="InCart")
