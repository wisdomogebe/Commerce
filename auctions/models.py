from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse # import reverse


class User(AbstractUser):
    pass


class Listing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True) # Can be improved to make null False
    title = models.CharField(max_length=20)
    description = models.TextField(max_length=200)
    category = models.ManyToManyField("Category", blank=True, related_name="listings")
    date = models.DateTimeField(auto_now_add=True)
    starting_bid = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.URLField(blank=True, null=True)
    closed = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        """ Returns the URL to access a particular listing instance. """
        return reverse('listing-detail', args=[str(self.id)])

class Bid(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="bids")
    amount = models.DecimalField(max_digits=6, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="comments")
    content = models.TextField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)

class Category(models.Model):
    name = models.CharField(max_length=20, unique=True)
    # You can improve this model by making the unique validation case-insensitive
    def __str__(self):
        return self.name

class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="watchlist", null=True)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="watchlist")    