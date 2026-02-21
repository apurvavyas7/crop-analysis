from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_page, name='upload'),
    path('history/', views.history_list, name='history'),
    path('login-success/', views.login_success, name='login_success'),
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile_view, name='profile'),
    path('set_language/', views.set_language, name='set_language'),
]