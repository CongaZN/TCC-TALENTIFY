# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Recrutamento', '0008_candidato_match_ai'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='candidato',
            name='curriculo',
            field=models.FileField(blank=True, null=True, upload_to='curriculos/'),
        ),
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='candidato',
            name='analise_ia',
            field=models.JSONField(blank=True, default=dict),
        ),
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='candidato',
            name='status_analise',
            field=models.CharField(default='Não analisado', max_length=30),
        ),
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.AddField(
            model_name='candidato',
            name='data_analise',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
