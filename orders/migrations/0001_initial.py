from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("warehouse", "0001_initial"),
        ("inventory", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("number", models.CharField(max_length=50, unique=True)),
                ("type", models.CharField(choices=[("INBOUND", "Inbound"), ("OUTBOUND", "Outbound")], max_length=10)),
                ("status", models.CharField(choices=[("NEW", "New"), ("PICKING", "Picking"), ("PACKED", "Packed"), ("SHIPPED", "Shipped"), ("CANCELLED", "Cancelled")], default="NEW", max_length=10)),
                ("created_at", models.DateTimeField()),
                ("warehouse", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="warehouse.warehouse")),
            ],
        ),
        migrations.CreateModel(
            name="OrderLine",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("qty_requested", models.IntegerField()),
                ("qty_fulfilled", models.IntegerField(default=0)),
                ("item", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="inventory.item")),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="lines", to="orders.order")),
            ],
        ),
    ]

