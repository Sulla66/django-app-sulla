from django.urls import path

from .views import hello_world_view, GroupsListView, ProductsListView


app_name = "myapiapp"

urlpatterns = [
    path("hello/", hello_world_view, name="hello"),
    path("groups/", GroupsListView.as_view(), name="groups"),
path("products/", ProductsListView.as_view(), name="products"),
]