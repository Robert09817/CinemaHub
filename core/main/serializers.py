from rest_framework import serializers

from .models import Genre, Hall, Movie, Session, Ticket


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = "__all__"


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = "__all__"

    def validate(self, attrs):
        release = attrs.get("release", getattr(self.instance, "release", None))
        release_year = attrs.get(
            "release_year", getattr(self.instance, "release_year", None)
        )
        if release is not None and release_year != release.year:
            raise serializers.ValidationError(
                {"release_year": "Must match the year in the release date."}
            )
        return attrs


class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = "__all__"


class SessionSerializer(serializers.ModelSerializer):
    free_seats = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = "__all__"

    def get_free_seats(self, obj):
        booked_seats = obj.ticket_set.count()
        return obj.auditorium.number_of_seats - booked_seats


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = "__all__"

    def validate(self, attrs):
        show = attrs.get("show", getattr(self.instance, "show", None))
        seat_number = attrs.get(
            "seat_number", getattr(self.instance, "seat_number", None)
        )

        if show is not None and seat_number is not None:
            if seat_number < 1 or seat_number > show.auditorium.number_of_seats:
                raise serializers.ValidationError(
                    {"seat_number": "Seat number is outside the hall capacity."}
                )

            tickets = Ticket.objects.filter(show=show, seat_number=seat_number)
            if self.instance is not None:
                tickets = tickets.exclude(pk=self.instance.pk)
            if tickets.exists():
                raise serializers.ValidationError(
                    {"seat_number": "This seat is already booked for the session."}
                )

        return attrs