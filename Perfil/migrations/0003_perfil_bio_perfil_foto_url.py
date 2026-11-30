# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):

    dependencies = [
        ('Perfil', '0002_alter_fotoperfil_id_alter_perfil_id'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='perfil',
            name='bio',
            field=models.TextField(blank=True),
        ),
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='perfil',
            name='foto_url',
            field=models.URLField(blank=True),
        ),
    ]