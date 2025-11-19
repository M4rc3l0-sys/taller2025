from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from usuarios import views as usuarios_views
from otApp import views as otViews
from django.views.generic import RedirectView


urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='registration/logout.html'), name='logout'),
    path('register/', usuarios_views.register_view, name='register'),
    path('', otViews.home, name='home'),
    path('', include('otApp.urls')),  # Cambia 'otapp' por el nombre real de tu app
    path('', include('otmApp.urls')),  # Cambia 'otapp' por el nombre real de tu app
    path('', include('otcApp.urls')),  # o path('otc/', include('otcApp.urls'))
]
