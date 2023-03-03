from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("make", views.make_listing, name="make"),
    path("listing/<str:listing_id>", views.listing_view, name="listing"),
    path("c/<str:category_name>", views.category_view, name="category"),
    path("c", views.categories_index, name="categories-index"),
    path("watch", views.watchlist, name="watchlist"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register")
]
