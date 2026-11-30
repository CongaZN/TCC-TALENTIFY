# Importa a função que associa endereços web a páginas do Django.
from django.urls import path
# Importa as funções deste app que respondem às requisições.
from . import views

# Relaciona cada endereço com a função que deve atender a requisição.
urlpatterns = [
    # A raiz do app abre a tela inicial.
    path('', views.index, name='index'),
    # O endereço de entrada mostra e processa o login.
    path('entrar/', views.login_view, name='login'),
    # O endereço de saída encerra a sessão.
    path('sair/', views.logout_view, name='logout'),
    # O endereço de cadastro cria uma conta nova.
    path('cadastrar/', views.cadastrar, name='cadastrar'),
    # O endereço de recuperação permite trocar uma senha esquecida.
    path('esqueci-senha/', views.esqueci_senha, name='esqueci_senha'),
    # A página de alteração de senha é destinada a contas já autenticadas.
    path('alterar-senha/', views.alterar_senha, name='alterar_senha'),

]