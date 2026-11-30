# Importa o recurso do Django para registrar endereços de página.
from django.urls import path
# Importa as views que atendem rotas do dashboard.
from . import views

# Associa cada caminho a uma função que apresenta ou altera dados do painel.
urlpatterns = [
    # Abre a página principal de indicadores.
    path('', views.index, name='main'),
    # Apaga o histórico de atividades após confirmação por POST.
    path('atividades/limpar/', views.limpar_atividades, name='limpar_atividades'),
    # Abre e salva o formulário para registrar uma exportação.
    path('exporta_relatorio/', views.exporta_relatorio, name='exporta_relatorio'),
    # Abre a página de gráficos.
    path('graficos/', views.graficos, name='graficos'),
    # Recebe sinais periódicos que mantêm presença online.
    path('presenca/heartbeat/', views.presence_heartbeat, name='presence_heartbeat'),
    # Remove o sinal quando a aba do administrador é encerrada.
    path('presenca/desconectar/', views.presence_disconnect, name='presence_disconnect'),
    # Mantém uma conexão de eventos para enviar alterações de presença.
    path('presenca/stream/', views.presence_stream, name='presence_stream'),
]