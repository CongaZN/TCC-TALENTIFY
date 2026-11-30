# Centraliza os endereços de administração, apps e mídia do projeto.
"""
URL configuration for tcc project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# Importa o painel administrativo padrão do Django.
from django.contrib import admin
# Lê se o projeto está em modo de desenvolvimento para liberar mídia local.
from django.conf import settings
# Fornece funções para montar caminhos e incluir rotas de outros apps.
from django.urls import path, include, re_path
# Expõe mídia enviada usando as regras seguras implementadas pelo projeto.
from .media_views import serve_uploaded_media

# Inclui as rotas principais e delega cada prefixo ao aplicativo correspondente.
urlpatterns = [
    path('', include('login.urls')),
    path('admin/', admin.site.urls),
    path('Cargos_Salarios/', include('Cargos_Salarios.urls')),
    path('Colaboradores/', include('Colaboradores.urls')),
    path('Configuracoes/', include('Configuracoes.urls')),
    path('Dashboard/', include('Dashboard.urls')),
    path('Desempenho/', include('Desempenho.urls')),
    path('Perfil/', include('Perfil.urls')),
    path('Recrutamento/', include('Recrutamento.urls')),
    path('Departamento/', include('Departamento.urls')),
]

# Só expõe arquivos de mídia por esta rota durante desenvolvimento local.
if settings.DEBUG:
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve_uploaded_media),
    ]
