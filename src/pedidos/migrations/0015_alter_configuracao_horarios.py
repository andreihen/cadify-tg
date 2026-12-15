import datetime

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('pedidos', '0014_alter_usuario_role'),
    ]

    operations = [
        migrations.AlterField(
            model_name='configuracao',
            name='inicio_expediente',
            field=models.TimeField(default=datetime.time(8, 0), verbose_name='Início do Expediente'),
        ),
        migrations.AlterField(
            model_name='configuracao',
            name='fim_expediente',
            field=models.TimeField(default=datetime.time(18, 0), verbose_name='Fim do Expediente'),
        ),
    ]
