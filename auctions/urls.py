from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("categories/", views.CategoryListView.as_view(), name="categories"),
    path("category/<int:pk>", views.CategoryDetailView.as_view(), name="category-detail"),
    path("createlisting", views.create_listing, name="createlisting"),
    path("listing/<int:pk>", views.ListingDetailView.as_view(), name="listing-detail"),
    path("listing/comment", views.comment_view, name="comment"),
    # path("listing/bid", views.bid_view, name="bid"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),  
    path("watchlist", views.watchlist_view, name="watchlist"),  
]
