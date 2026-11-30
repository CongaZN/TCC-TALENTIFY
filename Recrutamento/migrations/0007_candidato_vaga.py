# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models
import django.db.models.deletion


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Recrutamento', '0006_merge_0003_candidato_0005_alter_recrutamentogeral_departamento'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='candidato',
            name='vaga',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='Recrutamento.recrutamentogeral'),
        ),
    ]
