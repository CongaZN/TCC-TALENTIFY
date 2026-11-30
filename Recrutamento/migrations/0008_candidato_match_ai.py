# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import migrations, models


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Recrutamento', '0007_candidato_vaga'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='candidato',
            name='match_ai',
            field=models.DecimalField(
                blank=True,
                decimal_places=2,
                max_digits=5,
                null=True,
                validators=[MinValueValidator(0), MaxValueValidator(100)],
            ),
        ),
    ]