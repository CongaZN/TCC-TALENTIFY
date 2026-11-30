from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('Cargos_Salarios', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Departamento',
            fields=[],
            options={
                'proxy': True,
                'indexes': [],
                'constraints': [],
            },
            bases=('Cargos_Salarios.departamento',),
        ),
    ]