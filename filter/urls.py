from django.urls import path
# from .views import search_view
from . import views

urlpatterns = [
    path('', views.filter, name='filter'),
    path('search/', views.filter_search, name='filter_serch'),
    path('get_author_and_genre_by_category/', views.get_author_and_genre_by_category, name='get_author_and_genre_by_category'),
    path('get_genre_by_author/', views.get_genre_by_author, name='get_genre_by_author'),
]