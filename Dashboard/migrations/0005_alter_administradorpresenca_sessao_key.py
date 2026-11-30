# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):

    dependencies = [
        ('Dashboard', '0004_administradorpresenca'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AlterField(
            model_name='administradorpresenca',
            name='sessao_key',
            field=models.CharField(max_length=100),
        ),
    ]