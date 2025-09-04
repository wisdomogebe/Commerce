from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.views import generic,View

from .forms import BidForm, CommentForm, CreateListingForm
from .models import Bid, Category, Comment, Listing, User, Watchlist


def index(request):
    listings = Listing.objects.all()

    return render(request, "auctions/index.html", {"listings" : listings})


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")

# View for creating listing
@login_required
def create_listing(request):
    if request.method == "POST":
        form = CreateListingForm(request.POST)
        new_listing = form.save()
        new_listing.user = request.user
        new_listing.save()
        return HttpResponseRedirect(reverse("listing-detail", args=[new_listing.pk]))
    return render(request, "auctions/createlisting.html", {"form": CreateListingForm})

# View for Commenting
@login_required
def comment_view(request):
    if request.method == "POST":
        listing_id = request.POST["listing"]
        listing = Listing.objects.get(id=listing_id)
        form = CommentForm(request.POST)
        new_comment = form.save(commit=False)
        new_comment.user = request.user
        new_comment.listing = listing
        new_comment.save()
    return HttpResponseRedirect(reverse("listing-detail", args=[listing_id]))


# Class for listing detail
class ListingDetailView(generic.DetailView):
    model = Listing

    def get_context_data(self, **kwargs):
        # Call the base implementation first to get the context
        context = super(ListingDetailView, self).get_context_data(**kwargs)
        # I am creating new BidForm and CommentForm instances and adding them to the context 
        context['bid_form'] = BidForm(initial={"listing": self.get_object().id})
        context["comment_form"] = CommentForm
        highest_bid = self.object.bids.all().last() # Get the highest bid
        if highest_bid:
            context["auction_winner"] = highest_bid.user
        return context

    def post(self, request, **kwargs):
        if request.user.is_authenticated:
            if request.POST.get("close"):
                # Handles closing of an active listing 
                self.object = self.get_object()
                self.object.closed = True
                self.object.save()
                return HttpResponseRedirect(reverse("listing-detail", args=[self.get_object().id]))
            else:
                form = BidForm(request.POST)
                if not form.is_valid():
                    # Handles the rendering of invalid form with error message
                    return render(request, "auctions/listing_detail.html", {
                        "bid_form": form,
                        "comment_form": CommentForm,
                        "listing": self.get_object()
                    })
                else:
                    new_bid = form.save(commit=False)
                    new_bid.user = request.user
                    new_bid.save()  
                    return HttpResponseRedirect(reverse("listing-detail", args=[self.get_object().id]))
        else:
            return HttpResponseRedirect(f"{reverse('login')}?next={reverse('listing-detail', args=[self.get_object().id])}")
        

# Class for categories page
class CategoryListView(generic.ListView):
    model = Category

# Class for viewing listings that belong to a particular category
class CategoryDetailView(generic.DetailView):
    model = Category


@login_required
def watchlist_view(request):
    if request.method == "POST":
        if not request.POST.get("watchlist_item"):
            # Handles the addition of objects to the user's watchlist
            listing_id = request.POST["listing"]
            listing = Listing.objects.get(pk=listing_id)
            user = request.user
            watchlist = Watchlist()
            watchlist.user = request.user
            watchlist.listing = listing
            # user_watchlist = user.watchlist.all()
            
            # Saving the listing to the user's watchlist if it does not contain it.
            if not user.watchlist.filter(listing=listing):
                watchlist.save()
            return HttpResponseRedirect(reverse("listing-detail", args=[listing_id]))

        else:
            # Handles removal of objects from the user's watchlist
            watchlist_id = request.POST.get("watchlist_item")
            watchlist_item = Watchlist.objects.get(pk=watchlist_id)
            watchlist_item.delete()

    return render(request, "auctions/watchlist.html", {"user" : request.user})