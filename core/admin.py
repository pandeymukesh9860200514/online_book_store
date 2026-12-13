from django.contrib import admin
from .models import BooksModel, OrderModel, OrderItemsModel, CartModel, CartItemsModel

# Register your models here.
admin.site.register(BooksModel)
admin.site.register(OrderModel)
admin.site.register(OrderItemsModel)
admin.site.register(CartModel)
admin.site.register(CartItemsModel)