# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):

    dependencies = [
        ('Dashboard', '0003_atividade'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.CreateModel(
            name='AdministradorPresenca',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('usuario_nome', models.CharField(max_length=150)),
                ('sessao_key', models.CharField(max_length=100)),
                ('ultimo_sinal', models.DateTimeField(auto_now=True)),
            ],
            options={
                'constraints': [
                    models.UniqueConstraint(fields=('usuario_nome', 'sessao_key'), name='unique_admin_presence_session'),
                ],
            },
        ),
    ]