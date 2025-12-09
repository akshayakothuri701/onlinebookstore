from django.db import models
from django.contrib.auth.models import User  # default Django user

# Book details
class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    img = models.ImageField(upload_to='books/', blank=True, null=True)  # make sure MEDIA settings are correct
    static_image = models.CharField(max_length=200, blank=True, default='')  # filename under static/images/ when available
    price = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.TextField(default='', blank=True)  # For AI search
    category = models.CharField(max_length=100, default='Fiction', blank=True)  # For categorization
    
    def __str__(self):
        return self.title


# Cart model (stores which user added which book)
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book_name = models.CharField(max_length=200, default='Unknown')
    book_author = models.CharField(max_length=200, default='Unknown')
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    quantity = models.IntegerField(default=1)

    def total_price(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.book_name} ({self.user.username})"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book_name = models.CharField(max_length=200)
    book_author = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    paid = models.BooleanField(default=False)
    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.book_name}"
        
