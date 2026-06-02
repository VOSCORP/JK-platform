from django.urls import path
from . import views

app_name = 'complexes'

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('complex/<int:pk>/', views.complex_detail, name='complex_detail'),
    path('apartment/<int:pk>/', views.apartment_detail, name='apartment_detail'),
    path('apartment/<int:pk>/apply/', views.apply, name='apply'),
    path('apartment/<int:pk>/mortgage/', views.mortgage_calculator, name='mortgage_calculator'),
    path('favorites/', views.favorites, name='favorites'),
    path('favorites/add/<int:pk>/', views.add_favorite, name='add_favorite'),
    path('api/check-iin/', views.check_iin, name='check_iin'),
    path('commercial/', views.commercial_catalog, name='commercial_catalog'),
    path('commercial/<int:pk>/', views.commercial_detail, name='commercial_detail'),
    path('commercial/<int:pk>/apply/', views.commercial_apply, name='commercial_apply'),
    path('api/find-space/', views.find_space, name='find_space'),
]