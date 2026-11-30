# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('Configuracoes', '0002_alter_configuracao_id'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.CreateModel(
            name='ConfiguracaoUsuario',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('modo_escuro', models.BooleanField(default=False)),
                ('modo_contraste', models.BooleanField(default=False)),
                (
                    'tamanho_fonte',
                    models.CharField(
                        choices=[('P', 'Pequeno'), ('M', 'Médio'), ('G', 'Grande')],
                        default='M',
                        max_length=1,
                    ),
                ),
                ('receber_notificacoes', models.BooleanField(default=True)),
                ('exibir_dados', models.BooleanField(default=False)),
                (
                    'usuario',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='configuracao_usuario',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),
    ]
