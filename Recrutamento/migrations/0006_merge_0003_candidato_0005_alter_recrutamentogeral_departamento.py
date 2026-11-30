# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Recrutamento', '0003_candidato'),
        ('Recrutamento', '0005_alter_recrutamentogeral_departamento'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = []
