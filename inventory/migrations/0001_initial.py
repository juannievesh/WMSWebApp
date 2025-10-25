from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("warehouse", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Item",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("sku", models.CharField(max_length=64, unique=True)),
                ("name", models.CharField(max_length=200)),
                ("uom", models.CharField(default="EA", max_length=20)),
                ("barcode", models.CharField(blank=True, max_length=64, null=True)),
                ("is_active", models.BooleanField(default=True)),
            ],
        ),
        migrations.CreateModel(
            name="Inventory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("on_hand", models.IntegerField(default=0)),
                ("allocated", models.IntegerField(default=0)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("item", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="inventory.item")),
                ("location", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="warehouse.location")),
            ],
            options={"unique_together": {("item", "location")}},
        ),
        migrations.CreateModel(
            name="Movement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("qty", models.IntegerField()),
                ("reason", models.CharField(choices=[("RECEIPT", "Receipt"), ("PICK", "Pick"), ("MOVE", "Move"), ("ADJUST", "Adjust")], max_length=10)),
                ("created_at", models.DateTimeField()),
                ("from_location", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="moves_out", to="warehouse.location")),
                ("item", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="inventory.item")),
                ("to_location", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="moves_in", to="warehouse.location")),
            ],
        ),
    ]

