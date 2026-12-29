from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Genre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("genre_name", models.CharField(max_length=30)),
            ],
        ),
        migrations.CreateModel(
name="Hall",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("hall_name", models.CharField(max_length=30)),
                ("number_of_seats", models.IntegerField()),
            ],
        ),
        migrations.CreateModel(
            name="Movie",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=100)),
                ("duration", models.DurationField()),
                ("release", models.DateField()),
                ("release_year", models.IntegerField()),
                ("genre", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="main.genre")),
            ],
        ),
        migrations.CreateModel(
            name="Session",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField()),
                ("time", models.TimeField()),
                ("ticket_price", models.DecimalField(decimal_places=2, max_digits=6)),
                ("auditorium", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="main.hall")),
                ("film", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="main.movie")),
            ],
        ),
        migrations.CreateModel(
            name="Ticket",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("customer_name", models.CharField(max_length=100)),
                ("seat_number", models.IntegerField()),
                ("show", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="main.session")),
            ],
        ),
        migrations.AddConstraint(
            model_name="ticket",
            constraint=models.UniqueConstraint(
                fields=("show", "seat_number"),
                name="unique_seat_per_session",
            ),
        ),
    ]
