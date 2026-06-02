from django.urls import path
from . import views
from complexes import views as complexes_views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('developer/dashboard/', views.developer_dashboard, name='developer_dashboard'),
    path('developer/applications/', complexes_views.developer_applications, name='developer_applications'),
    path('developer/applications/<int:pk>/<str:app_type>/', complexes_views.developer_application_detail, name='developer_application_detail'),
    path('developer/applications/<int:pk>/<str:app_type>/action/', complexes_views.developer_application_action, name='developer_application_action'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/<str:token>/', views.reset_password, name='reset_password'),
]
