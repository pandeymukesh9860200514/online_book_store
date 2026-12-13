from django.db import models
from django.contrib.auth.models import User

# Create your models here.
# class UserModel(models.Model):
#     name = models.CharField(max_length=50)
#     email = models.EmailField(unique=True)
#     password = models.CharField(max_length=20)
#     phone = models.CharField(max_length=15)
#     address = models.CharField(max_length=50)

#     def __str__(self):
#         return self.name

class CategoryModel(models.Model):
    name = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.name

class BooksModel(models.Model):
    title = models.CharField(max_length=50)
    author = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    image = models.ImageField(upload_to='books/', blank=True, null=True)
    stock = models.IntegerField(default=0)
    description = models.TextField()
    category = models.ManyToManyField(CategoryModel, blank=True)

    def __str__(self):
        return self.title


class CartModel(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total(self):
        # add up the subtotal of every item in this cart
        return sum(item.subtotal for item in self.items.all())

    def __str__(self):
        return f"Cart of {self.user.username}"


class CartItemsModel(models.Model):
    cart = models.ForeignKey(CartModel, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(BooksModel, on_delete=models.PROTECT)
    quantity = models.IntegerField(default=1)

    class Meta:
        unique_together = ('cart','book') 

    @property
    def subtotal(self):
        # price x quantity for this one item
        return self.book.price * self.quantity

    def __str__(self):
        return f"{self.book.title} X {self.quantity}"

class OrderModel(models.Model):
    STATUS_CHOICES = [
        ('pending','Pending'),
        ('confirmed','Confirmed'),
        ('shipped','Shipped'),
        ('delivered','Delivered'),
        ('cancelled','Cancelled'),
    ]
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    order_date = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(max_digits=7, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"
    

class OrderItemsModel(models.Model):
    order = models.ForeignKey(OrderModel, on_delete=models.CASCADE)
    book = models.ForeignKey(BooksModel, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=7, decimal_places=2)


class PaymentModel(models.Model):
    order = models.OneToOneField(OrderModel, on_delete=models.PROTECT)
    pidx = models.CharField(max_length=100, unique=True)
    amount = models.DecimalField(max_digits=7, decimal_places=2)
    status = models.CharField(max_length=20)
    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for Order #{self.order.id}"
