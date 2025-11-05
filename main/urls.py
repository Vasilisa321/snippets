from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('applications/create/', views.create_application, name='create_application'),
    path('applications/delete/<int:pk>/', views.delete_application, name='delete_application'),
    path('superadmin/', views.admin_dashboard, name='admin_dashboard'),
    path('superadmin/application/<int:pk>/', views.update_application_status, name='update_application_status'),
    path('superadmin/categories/', views.manage_categories, name='manage_categories'),
]