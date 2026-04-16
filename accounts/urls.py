from django.urls import path
from . import views
app_name = "accounts" #GPT

urlpatterns = [
    path('register/', views.register_view, name='registerUser'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('login/', views.login_view, name='loginUser'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logout/', views.logout_view, name='logoutUser'),  
]