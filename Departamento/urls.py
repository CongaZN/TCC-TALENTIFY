# Importa a função que registra caminhos de URL no Django.
from django.urls import path

# Importa as views deste app para associar cada endereço à sua resposta.
from . import views

# Dá um namespace próprio para usar esses nomes sem conflito com outros apps.
app_name = 'departamento'

# Rotas nomeadas conectam cada endereço à view responsável.
urlpatterns = [
    # Abre a página HTML com a lista de departamentos.
    path('pagina/', views.pagina_departamentos, name='pagina'),
    # Abre e processa o formulário tradicional de criação.
    path('novo-departamento/', views.novo_departamento, name='novo_departamento'),
    # Expõe a lista em JSON para chamadas de dados.
    path('', views.listar_departamentos, name='listar'),
    # Gera uma sugestão de descrição usando o serviço de IA.
    path('descricao/gerar/', views.sugerir_descricao_departamento, name='gerar_descricao'),
    # Cria um departamento por uma requisição de dados.
    path('novo/', views.criar_departamento, name='criar'),
    # Exibe ou salva alterações do departamento identificado pelo número.
    path('<int:pk>/editar/', views.editar_departamento, name='editar'),
    # Remove o departamento identificado pelo número.
    path('<int:pk>/excluir/', views.excluir_departamento, name='excluir'),
]