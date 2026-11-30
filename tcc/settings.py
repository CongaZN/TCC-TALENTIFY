import os
from pathlib import Path
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

# Descobre a raiz do projeto para localizar arquivos de ambiente, templates e mídia.
BASE_DIR = Path(__file__).resolve().parent.parent

# Carrega variáveis locais do arquivo .env sem substituir variáveis já exportadas.
load_dotenv(BASE_DIR / '.env')

# Lê credenciais e modelo usados pelos serviços de IA.
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')

# Converte a opção de ambiente em booleano para ativar ou desativar desenvolvimento.
DEBUG = os.getenv('DJANGO_DEBUG', 'False').strip().lower() in {'1', 'true', 'yes', 'on'}

# Obtém a chave que protege cookies, sessões e mecanismos internos do Django.
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')
# Exige chave explícita em produção e cria chave temporária apenas em desenvolvimento.
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = get_random_secret_key()
    else:
        raise ImproperlyConfigured(
            'Defina DJANGO_SECRET_KEY no arquivo .env ou nas variáveis de ambiente.'
        )

# Lê domínios permitidos e remove entradas vazias ou espaços extras.
ALLOWED_HOSTS = [
    "tcc-talentify-production.up.railway.app",
] + [
    host.strip()
    for host in os.getenv('DJANGO_ALLOWED_HOSTS', '').split(',')
    if host.strip()
]
# Impede iniciar em produção sem uma lista explícita de domínios confiáveis.
if not DEBUG and not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        'Defina DJANGO_ALLOWED_HOSTS com os domínios permitidos em produção.'
    )
    
CSRF_TRUSTED_ORIGINS = [
    "https://tcc-talentify-production.up.railway.app",
]
# Registra recursos nativos do Django e aplicativos próprios do sistema.
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'login',
    'Cargos_Salarios',
    'Colaboradores',
    'Configuracoes',
    'Dashboard',
    'Desempenho',
    'Perfil',
    'Recrutamento',
    'Departamento',
]

# Encadeia segurança, sessões, autenticação e processamento de requisições.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'tcc.middleware.SessionAuthenticationMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
]

# Define o módulo que centraliza o roteamento de URLs.
ROOT_URLCONF = 'tcc.urls'

# Configura onde localizar e como renderizar templates Django.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'Perfil.context_processors.sidebar_profile',
            ],
        },
    },
]


# Expõe a aplicação ao servidor WSGI.
WSGI_APPLICATION = 'tcc.wsgi.application'

# Permite selecionar o backend do banco por variável de ambiente.
DB_ENGINE = os.getenv('DB_ENGINE', 'django.db.backends.mysql')

# Monta a conexão com valores do ambiente e configurações locais do banco.
DATABASES = {
    'default': {
        'ENGINE': DB_ENGINE,
        'NAME': os.getenv('DB_NAME', 'talentify'),
        'USER': os.getenv('DB_USER', ''),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '3306'),
        'OPTIONS': {
            'init_command': "SET SESSION default_storage_engine=INNODB",
        } if DB_ENGINE == 'django.db.backends.mysql' else {},
    }
}

# Ativa validações padrão para reduzir senhas fracas ou relacionadas à conta.
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Impede JavaScript de ler o cookie de sessão e exige HTTPS fora de DEBUG.
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'same-origin'
# Define português brasileiro para mensagens e formatação do Django.
LANGUAGE_CODE = 'pt-br'

# Usa o fuso de São Paulo para datas e horários apresentados no sistema.
TIME_ZONE = 'America/Sao_Paulo'

USE_I18N = True

USE_TZ = True
# Define endereços e diretórios de recursos estáticos e arquivos enviados.
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django.request': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
        'login': {
            'handlers': ['console'],
            'level': 'ERROR',
            'propagate': False,
        },
    },
}
