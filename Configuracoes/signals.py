# Obtém a classe de usuário ativa no projeto sem fixar um modelo específico.
from django.contrib.auth import get_user_model
# Observa o sinal emitido depois que um objeto é salvo.
from django.db.models.signals import post_save
# Permite registrar uma função para responder ao sinal.
from django.dispatch import receiver

# Importa o modelo que guarda preferências por conta.
from .models import ConfiguracaoUsuario


# Cria as preferências padrão quando uma conta nova é salva.
@receiver(post_save, sender=get_user_model())
def criar_configuracao_usuario(sender, instance, created, **kwargs):
    # Evita sobrescrever preferências quando a conta existente é atualizada.
    if created:
        # Cria um registro padrão ou reutiliza um já existente.
        ConfiguracaoUsuario.objects.get_or_create(usuario=instance)