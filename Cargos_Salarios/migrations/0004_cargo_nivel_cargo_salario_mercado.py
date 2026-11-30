# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Cargos_Salarios', '0003_alter_cargo_id_alter_salario_id'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='cargo',
            name='nivel',
            field=models.CharField(default='Técnico (Y2)', max_length=50),
        ),
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='cargo',
            name='salario_mercado',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True),
        ),
    ]
