# Importa a função do Django que liga endereços às views.
from django.urls import path
# Importa as views deste app.
from . import views

# Isola os nomes de rota para evitar conflitos entre aplicativos.
app_name = 'configuracoes' 

# Associa cada caminho às páginas e ações de configuração.
urlpatterns = [
    # Abre a página de preferências por usuário e configurações gerais.
    path('', views.configuracoes_view, name='index'),
    # Atualiza uma preferência global enviada pela interface.
    path('preferencia/', views.preference_toggle, name='preference_toggle'),
    # Abre e salva uma nova configuração global.
    path('novo/', views.configuracao_create, name='create'),
    # Abre ou salva alterações de uma configuração existente.
    path('<int:pk>/editar/', views.configuracao_update, name='update'),
    # Confirma e executa a exclusão de uma configuração.
    path('<int:pk>/excluir/', views.configuracao_delete, name='delete'),
]