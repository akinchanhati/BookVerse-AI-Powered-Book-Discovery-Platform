from django.urls import path
# from .views import search_view
from . import views

urlpatterns = [
    path('', views.search_view, name='search'),

]