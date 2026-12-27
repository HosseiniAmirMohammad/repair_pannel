# Generated manually for the mobile repair shop terminology.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0002_alter_order_options_alter_order_id"),
    ]

    operations = [
        migrations.RenameField(
            model_name="order",
            old_name="car",
            new_name="device",
        ),
        migrations.AlterField(
            model_name="order",
            name="device",
            field=models.CharField(max_length=100, verbose_name="مدل گوشی"),
        ),
    ]
