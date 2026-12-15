from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('pedidos', '0013_servico_requer_implante'),
    ]

    operations = [
        migrations.AlterField(
            model_name='usuario',
            name='role',
            field=models.CharField(
                choices=[
                    ('ADMIN', 'Administrador Geral'),
                    ('GESTOR', 'Gestor'),
                    ('OPERADOR', 'Operador'),
                    ('DENTISTA', 'Dentista'),
                ],
                default='DENTISTA',
                max_length=20,
            ),
        ),
    ]
