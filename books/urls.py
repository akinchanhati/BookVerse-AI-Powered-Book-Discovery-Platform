from django.urls import path
from . import views

urlpatterns = [
    path('details/<int:id>/', views.book_detail, name='book_detail')
]