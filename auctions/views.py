from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, Http404
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.conf import settings

from .models import User, Listing, Bid, Comment, Watchlist, categories

def index(request):
    return render(request, "auctions/index.html", {
        "listings": Listing.objects.filter(active=True).order_by("-id"),
    })

@login_required
def make_listing(request):
    if request.method == "POST":
        if not request.POST["name"] or not request.POST["description"] or not request.POST["price"] or not request.user:
            return HttpResponseRedirect(reverse("make"))
        Listing.objects.create(
            name=request.POST["name"],
            description=request.POST["description"],
            user=request.user,
            start_bid=int(float(request.POST["price"].replace(',', ''))),
            image=request.POST["image"],
            category=request.POST["category"]
        )
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/make_listing.html", {
            "categories": categories
        })

def categories_index(request):
    return render(request, "auctions/categories_index.html", {
        "categories": categories
    })

def category_view(request, category_name):
    def retrieve(iterable, query):
        for array in iterable:
            if array[0] == query:
                return array
        return False
    category = retrieve(categories, category_name)
    if not category:
        raise Http404("Page Not Found")
    return render(request, "auctions/category.html", {
        "category": category,
        "listings": Listing.objects.filter(category=category_name),
    })

@login_required
def watchlist(request):
    # if watchlist doesn't exist, create watchlist
    if not Watchlist.objects.filter(user=request.user).exists():
        Watchlist.objects.create(user=request.user)
    if request.method == "POST":
        if "id" in request.POST.keys():
            listing = get_object_or_404(Listing, id=request.POST["id"])
            watchlist = get_object_or_404(Watchlist, user=request.user)
            watchlist.listings.add(listing)
            watchlist.save()
        elif "r-id" in request.POST.keys():
            listing = get_object_or_404(Listing, id=request.POST["r-id"])
            watchlist = get_object_or_404(Watchlist, user=request.user)
            watchlist.listings.remove(listing)
            watchlist.save()
        return HttpResponseRedirect(reverse("watchlist"))
    else:
        watchlist = get_object_or_404(Watchlist, user=request.user)
        return render(request, "auctions/watchlist.html", {
            "watchlist": watchlist,
        })

def listing_view(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    comments = Comment.objects.filter(listing=listing).order_by("-time")
    # check if user is seller
    if request.user != listing.user:
        seller = False
    else:
        seller = True
    # check if user is highest bidder
    if listing.bid_set.exists():
        highest = listing.bid_set.order_by('amount')[0].user
    else:
        highest = None
    if request.method == "GET":
        return render(request, "auctions/listing.html", {
            "listing": listing,
            "seller": seller,
            "highest_bidder": request.user == highest,
            "comments": comments,
        })
    else:
        message = ""
        # bid
        if "price" in request.POST.keys():
            price = float(request.POST["price"])
            if (price > listing.price or (price == listing.start_bid and price == listing.price)) and not Bid.objects.filter(listing=listing, amount=price).exists():
                Bid.objects.create(user=request.user, listing=listing, amount=price)
                listing.price = price
                listing.save()
            else:
                message = "Please enter a price higher than the current bid."
        # comment
        elif "comment" in request.POST.keys():
            if len(request.POST["comment"]) <= 0:
                message = "Try typing in something before you post."
            else:
                try:
                    Comment.objects.create(
                        user=request.user,
                        text=request.POST["comment"],
                        listing=listing,
                    )
                except:
                    message = "Error creating comment, please try again later."
        # close listing
        elif "close" in request.POST.keys():
            try:
                listing.active = False
                listing.save()
            except:
                message = "Error closing listing, please try again later."
        # invalid
        else:
            message = "Invalid submission."
        if message != "":
            return render(request, "auctions/listing.html", {
                "listing": listing,
                "seller": seller,
                "highest_bidder": request.user == highest,
                "message": message,
                "comments": comments,
            })
        else:
            return HttpResponseRedirect(reverse("listing", args=[listing_id]))


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            if request.POST["next"] and request.POST["next"] != "None":
                print("Hi", request.POST["next"])
                try:
                    return HttpResponseRedirect(f"{request.POST['next'].replace('//', '').replace('http', '')}")
                except:
                    return HttpResponseRedirect(reverse("index"))
            else:
                return HttpResponseRedirect(reverse("index"))

        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        try:
            next = request.GET["next"]
        except:
            next = ""
        return render(request, "auctions/login.html", {
            "next": next,
        })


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
