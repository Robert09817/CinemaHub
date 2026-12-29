from django.contrib import admin

from .models import Genre, Hall, Movie, Session, Ticket


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("genre_name",)
    search_fields = ("genre_name",)


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ("hall_name", "number_of_seats")
    search_fields = ("hall_name",)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "genre", "release_year", "release")
    list_filter = ("genre", "release_year")
    search_fields = ("title",)


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("film", "auditorium", "date", "time", "ticket_price")
    list_filter = ("date", "auditorium")
    search_fields = ("film__title", "auditorium__hall_name")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "show", "seat_number")
    list_filter = ("show__date",)
    search_fields = ("customer_name", "show__film__title")
