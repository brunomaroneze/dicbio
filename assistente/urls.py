from django.urls import path

from . import views

app_name = 'assistente'

urlpatterns = [
    path('', views.assistente, name='assistente'),
    path('avaliar/', views.avaliar_resposta, name='avaliar'),
]
