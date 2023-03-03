from django.contrib.auth.models import AbstractUser
from django.db import models

categories = (
    ('fashion', 'Fashion'),
    ('home', 'Home'),
    ('electronics', 'Electronics'),
    ('toys', 'Toys'),
)

class User(AbstractUser):
    pass

class Listing(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    image = models.CharField(blank=True, max_length=500, default="https://images.unsplash.com/photo-1585314062604-1a357de8b000?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=1471&q=80")
    category = models.CharField(max_length=11, choices=categories, blank=True)
    created = models.DateTimeField(auto_now_add=True, null=True)
    start_bid = models.FloatField()
    price = models.FloatField(editable=False)
    active = models.BooleanField(default=True)

    def __str__ (self):
        return f"{self.id}: {self.name}"

    def save(self, *args, **kwargs):
        self.start_bid = round(self.start_bid, 2)
        if not self.price:
            self.price = self.start_bid
        if not self.image:
            self.image = "https://images.unsplash.com/photo-1585314062604-1a357de8b000?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=1471&q=80"
        return super().save(*args, **kwargs) 

class Bid(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.FloatField()

    def __str__ (self):
        return f"{self.listing}: {self.amount}"

    def save(self, *args, **kwargs):
        self.amount = round(self.amount, 2)
        return super().save(*args, **kwargs) 

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, null=True)
    text = models.TextField()
    time = models.DateTimeField(auto_now_add=True)

    def __str__ (self):
        return f"{self.user}: {self.text[:10]}"

class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, unique=True)
    listings = models.ManyToManyField(Listing, null=True)
    def __str__ (self):
        return f"Watchlist for {self.user}"