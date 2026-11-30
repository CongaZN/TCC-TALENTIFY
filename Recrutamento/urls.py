# Liga endereços de recrutamento às funções que atendem cada operação.
# O nome do módulo ajuda a identificar o arquivo dentro do app.
from django.urls import path
# Importa as views que processam páginas e requisições deste app.
from . import views

# Cria um namespace para as rotas de vagas e candidatos.
app_name = 'vagas'

# Declara os caminhos nomeados que templates e views podem reutilizar.
urlpatterns = [
    # Mostra a página geral de vagas e candidatos.
    path('', views.index, name='index'),
    # Abre e salva o formulário para uma nova vaga.
    path('nova-vaga/', views.recrutamento_geral_create, name='nova_vaga'),
    # Sugere dados de vaga a partir do cargo selecionado.
    path('sugerir-dados-vaga/', views.sugerir_dados_vaga, name='sugerir_dados_vaga'),
    # Cadastra um candidato e analisa seu currículo.
    path('novo-candidato/', views.candidato_create, name='novo_candidato'),
    # Analisa um PDF enviado antes de salvar o cadastro do candidato.
    path('analisar-curriculo-upload/', views.analisar_curriculo_upload, name='analisar_curriculo_upload'),
    # Abre ou salva alterações de uma vaga existente.
    path('vaga/<int:pk>/editar/', views.recrutamento_geral_update, name='editar_vaga'),
    # Remove uma vaga identificada pela chave primária.
    path('vaga/<int:pk>/excluir/', views.recrutamento_geral_delete, name='excluir_vaga'),
    # Mostra detalhes de um candidato ou de uma vaga.
    path('ver-mais/', views.ver_mais, name='ver_mais'),
    # Registra a rejeição de um candidato.
    path('candidato/<int:pk>/rejeitar/', views.candidato_rejeitar, name='rejeitar_candidato'),
    # Converte um candidato aprovado em colaborador.
    path('candidato/<int:pk>/cadastrar-colaborador/', views.candidato_converter, name='cadastrar_colaborador'),
    # Executa análise de IA nos currículos associados à vaga.
    path('vaga/<int:pk>/analisar-ia/', views.analisar_com_ia, name='analisar_ia'),
]
