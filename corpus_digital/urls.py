from django.urls import path
from . import views

app_name = 'corpus_digital'

urlpatterns = [
    path('', views.home, name='corpus'),
    path('busca/', views.busca, name='busca'),  # antes do slug, que também casaria com 'busca'
    path('documentacao/', views.documentacao, name='documentacao'),
    path('documentacao/<slug:texto>/', views.documentacao, name='documentacao_texto'),
    path('<slug:slug>/', views.home, name='obra_detalhe'),
    path('<slug:slug>/busca/', views.busca_obra, name='busca_obra'),
]
