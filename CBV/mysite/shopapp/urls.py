from django.urls import path

from .views import (
    ShopIndexView,
    GroupslistView,
    ProductDetailsView,
    ProductsListView,
    OrdersListView,
    OrderDetailView,
)

app_name = "shopapp"

urlpatterns = [
    path("", ShopIndexView.as_view(), name="index"),
    path("groups/", GroupslistView.as_view() , name="groups_list"),
    path("products/", ProductsListView.as_view(), name="products_list"),
    path("products/<int:pk>", ProductDetailsView.as_view(), name ="product_details"),
    path("orders/", OrdersListView.as_view(), name="orders_list"),
    path("orders/<int:pk>/", OrderDetailView.as_view(), name="order_details"),
]