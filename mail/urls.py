from django.urls import path
from . import views

app_name = 'mail'

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('starred/', views.starred, name='starred'),
    path('message/<int:pk>/', views.message_detail, name='message_detail'),
    path('message/<int:pk>/star/', views.toggle_star, name='toggle_star'),
    path('message/<int:pk>/delete/', views.delete_message, name='delete_message'),
    path('mark-all-read/', views.mark_all_read, name='mark_all_read'),
]