# Importa a função do Django que associa endereços a views.
from django.urls import path
# Importa as funções deste app que respondem às rotas.
from . import views
# Mantém nomes das rotas isolados dos outros aplicativos.
app_name = 'desempenho'
# Associa cada caminho às páginas ou ações de avaliação.
urlpatterns = [
    # Abre a página geral com indicadores e avaliações.
    path('', views.index, name='index'),
    # Abre e salva uma nova avaliação individual.
    path('cadastrar/', views.desempenho_colaborador_create, name='cadastrar'),
    # Abre e salva alterações para a avaliação indicada.
    path('<int:pk>/editar/', views.desempenho_colaborador_update, name='editar'),
    # Confirma e executa a exclusão da avaliação indicada.
    path('<int:pk>/excluir/', views.desempenho_colaborador_delete, name='excluir'),
]