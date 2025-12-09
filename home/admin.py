from django.contrib import admin
from .models import Book, Cart, Order

admin.site.register(Book)
admin.site.register(Cart)
admin.site.register(Order)
