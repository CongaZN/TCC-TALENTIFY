# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models


# Função repair_perfil_columns — concentra esta parte da lógica do sistema.
def repair_perfil_columns(apps, schema_editor):
    perfil_model = apps.get_model('Perfil', 'Perfil')
    existing_columns = {
        column.name
        for column in schema_editor.connection.introspection.get_table_description(
            schema_editor.connection.cursor(),
            perfil_model._meta.db_table,
        )
    }

    # Verifica uma condição antes de executar o bloco abaixo.
    if 'bio' not in existing_columns:
        schema_editor.add_field(
            perfil_model,
            perfil_model._meta.get_field('bio'),
        )

    # Verifica uma condição antes de executar o bloco abaixo.
    if 'foto_url' not in existing_columns:
        schema_editor.add_field(
            perfil_model,
            perfil_model._meta.get_field('foto_url'),
        )


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Perfil', '0003_perfil_bio_perfil_foto_url'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        migrations.RunPython(repair_perfil_columns, migrations.RunPython.noop),
    ]
