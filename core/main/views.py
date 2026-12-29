from django.shortcuts import render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.db.models import Prefetch
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Genre, Hall, Movie, Session, Ticket
from .serializers import (
    GenreSerializer,
    HallSerializer,
    MovieSerializer,
    SessionSerializer,
    TicketSerializer,
)


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS or bool(
            request.user and request.user.is_staff
        )


class TicketAccessPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.method == "POST" or bool(
            request.user and request.user.is_staff
        )


def home(request):
    sessions = list(
        Session.objects.select_related("film", "film__genre", "auditorium")
        .prefetch_related(
            Prefetch(
                "ticket_set",
                queryset=Ticket.objects.only("seat_number"),
            )
        )
        .filter(date__gte=timezone.localdate())
        .order_by("date", "time")[:12]
    )
    for session in sessions:
        booked_seats = {ticket.seat_number for ticket in session.ticket_set.all()}
        session.available_seats = [
            seat_number
            for seat_number in range(1, session.auditorium.number_of_seats + 1)
            if seat_number not in booked_seats
        ]

    movies = Movie.objects.select_related("genre").distinct()[:12]
    return render(
        request,
        "main/home.html",
        {"sessions": sessions, "movies": movies},
    )


class GenreViewSet(viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsAdminOrReadOnly]


class MovieViewSet(viewsets.ModelViewSet):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get("search")
        title = self.request.query_params.get("title")
        genre = self.request.query_params.get("genre")

        if search:
            queryset = queryset.filter(title__icontains=search)
        if title:
            queryset = queryset.filter(title__icontains=title)
        if genre:
            if genre.isdigit():
                queryset = queryset.filter(genre_id=genre)
            else:
                queryset = queryset.filter(genre__genre_name__icontains=genre)

        return queryset


class HallViewSet(viewsets.ModelViewSet):
    queryset = Hall.objects.all()
    serializer_class = HallSerializer
    permission_classes = [IsAdminOrReadOnly]


class SessionViewSet(viewsets.ModelViewSet):
    queryset = Session.objects.all()
    serializer_class = SessionSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(detail=False, methods=["get"], url_path="today")
    def today(self, request):
        date = request.query_params.get("date")
        session_date = parse_date(date) if date else timezone.localdate()
        if date and session_date is None:
            return Response(
                {"date": "Invalid date. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        sessions = self.get_queryset().filter(date=session_date)
        page = self.paginate_queryset(sessions)
        if page is not None:
            return self.get_paginated_response(
                self.get_serializer(page, many=True).data
            )
        return Response(self.get_serializer(sessions, many=True).data)

    @action(detail=True, methods=["get"], url_path="free-seats")
    def free_seats(self, request, pk=None):
        session = self.get_object()
        free_seats = (
            session.auditorium.number_of_seats - session.ticket_set.count()
        )
        return Response(
            {
                "session": session.pk,
                "free_seats": free_seats,
            }
        )


class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    permission_classes = [TicketAccessPermission]
