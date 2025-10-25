from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Warehouse",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("code", models.CharField(max_length=30, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name="Location",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=50)),
                ("type", models.CharField(choices=[("STOCK", "Stock"), ("PICKING", "Picking"), ("RECEIVING", "Receiving"), ("SHIPPING", "Shipping")], default="STOCK", max_length=20)),
                ("is_active", models.BooleanField(default=True)),
                ("warehouse", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="locations", to="warehouse.warehouse")),
            ],
            options={"unique_together": {("warehouse", "code")}},
        ),
    ]

