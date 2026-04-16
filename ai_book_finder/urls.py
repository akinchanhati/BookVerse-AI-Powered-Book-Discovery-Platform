from django.contrib import admin
from django.urls import path,include
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.home, name='home'),
    path('about', views.about, name='about'),       # About Page
    path('contact', views.contact, name='contact'),     # Contact Page

    path('account/', include('accounts.urls')),
    path('book/', include('books.urls')),
    path('search/', include('search.urls')),
    path('filter/', include('filter.urls')),
    
]