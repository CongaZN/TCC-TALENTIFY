# Importa a função do Django que liga caminhos a views.
from django.urls import path
# Importa as views deste app para registrar suas páginas.
from . import views

# Mantém os nomes das rotas isolados dos outros aplicativos.
app_name = 'colaboradores'

# Declara os endereços disponíveis para a interface de colaboradores.
urlpatterns = [
    # Abre a listagem de pessoas e seus resumos.
    path('', views.index, name='index'),
    # Abre e salva o formulário para incluir um colaborador.
    path('novo/', views.colaborador_create, name='colaborador_create'),
    # Abre ou salva alterações da pessoa identificada pela chave.
    path('<int:pk>/editar/', views.colaborador_update, name='colaborador_update'),
    # Confirma ou executa a remoção da pessoa identificada pela chave.
    path('<int:pk>/excluir/', views.colaborador_delete, name='colaborador_delete'),
]