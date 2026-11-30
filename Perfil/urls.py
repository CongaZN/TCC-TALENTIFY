# Importa o recurso do Django para ligar endereços a views.
from django.urls import path
# Importa as views que atendem as páginas do perfil.
from . import views
# Define um espaço de nomes para evitar conflitos com rotas de outros apps.
app_name = 'perfil'
# Associa cada caminho deste app à função responsável por atendê-lo.
urlpatterns = [
    # Abre a página principal do perfil.
    path('', views.index, name='index'),
    # Recebe alterações enviadas pelo formulário de edição.
    path('editar/', views.perfil_edit, name='editar'),
]