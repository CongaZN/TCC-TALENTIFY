# Importa o recurso que liga endereços às views do Django.
from django.urls import path
# Importa as views que processam as páginas e ações deste app.
from . import views
# Define um namespace próprio para os nomes das rotas.
app_name = 'cargo_salario'
# Associa cada caminho a uma função que atende sua operação.
urlpatterns = [
    # Abre a página geral de cargos, departamentos e salários.
    path('', views.index, name='index'),
    # Recebe um pedido de sugestão salarial para um cargo.
    path('sugerir-salarios/', views.salary_suggestion, name='salary_suggestion'),
    # Abre e salva o formulário para um cargo novo.
    path('novo/', views.cargo_create, name='cargo_create'),
    # Abre ou salva alterações de um cargo existente.
    path('<int:pk>/editar/', views.cargo_update, name='cargo_update'),
    # Confirma ou executa a exclusão de um cargo.
    path('<int:pk>/excluir/', views.cargo_delete, name='cargo_delete'),
]