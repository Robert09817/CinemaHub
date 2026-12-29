from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Genre(models.Model):
    genre_name = models.CharField(max_length=30)

    def __str__(self):
        return self.genre_name


class Movie(models.Model):
    title = models.CharField(max_length=100)
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    duration = models.DurationField()
    release = models.DateField()
    release_year = models.IntegerField()

    def clean(self):
        if self.release and self.release_year != self.release.year:
            raise ValidationError(
                {"release_year": "Must match the year in the release date."}
            )

    def __str__(self):
        return self.title


class Hall(models.Model):
    hall_name = models.CharField(max_length=30)
    number_of_seats = models.IntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(number_of_seats__gte=1),
                name="hall_seat_count_positive",
            )
        ]

    def __str__(self):
        return self.hall_name


class Session(models.Model):
    film = models.ForeignKey(Movie, on_delete=models.CASCADE)
    auditorium = models.ForeignKey(Hall, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    ticket_price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ticket_price__gte=0),
                name="session_ticket_price_nonnegative",
            )
        ]

    def __str__(self):
        return f"{self.film.title} - {self.auditorium.hall_name} - {self.date} {self.time}"


class Ticket(models.Model):
    customer_name = models.CharField(max_length=100)
    show = models.ForeignKey(Session, on_delete=models.CASCADE)
    seat_number = models.IntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["show", "seat_number"],
                name="unique_seat_per_session",
            ),
            models.CheckConstraint(
                condition=models.Q(seat_number__gte=1),
                name="ticket_seat_number_positive",
            ),
        ]

    def clean(self):
        if self.show_id and self.seat_number:
            if self.seat_number > self.show.auditorium.number_of_seats:
                raise ValidationError(
                    {"seat_number": "Seat number is outside the hall capacity."}
                )

    def __str__(self):
        return (
            f"Ticket for {self.show.film.title} at "
            f"{self.show.auditorium.hall_name}, Seat {self.seat_number}"
        )
