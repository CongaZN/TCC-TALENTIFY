# COMENTÁRIOS EXPLICATIVOS ADICIONADOS AUTOMATICAMENTE — código original preservado.
from django.db import migrations, models
import django.db.models.deletion


# Classe Migration — concentra esta parte da lógica do sistema.
class Migration(migrations.Migration):
    dependencies = [
        ('Cargos_Salarios', '0004_cargo_nivel_cargo_salario_mercado'),
        ('Recrutamento', '0002_alter_recrutamentogeral_id_and_more'),
    ]

    # Define as operações que a migração executará no banco de dados.
    operations = [
        # Executa uma alteração de estrutura ou dados durante a migração.
        migrations.CreateModel(
            name='Candidato',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=150)),
                ('email', models.EmailField(max_length=254)),
                ('telefone', models.CharField(max_length=30)),
                ('pretensao_salarial', models.DecimalField(decimal_places=2, max_digits=10)),
                ('resumo', models.TextField(blank=True)),
                ('data_cadastro', models.DateField(auto_now_add=True)),
                ('cargo', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='Cargos_Salarios.cargo')),
            ],
        ),
    ]

