from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Genre, Hall, Movie, Session, Ticket


class CinemaApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin_client = APIClient()
        admin = get_user_model().objects.create_user(
            username="test-admin",
            password="test-password",
            is_staff=True,
            is_superuser=True,
        )
        self.admin_client.force_authenticate(user=admin)
        self.genre = Genre.objects.create(genre_name="Drama")
        self.hall = Hall.objects.create(hall_name="Main Hall", number_of_seats=5)
        self.movie = Movie.objects.create(
            title="Example Movie",
            genre=self.genre,
            duration=timedelta(hours=2),
            release=date(2020, 1, 1),
            release_year=2020,
        )
        self.session = Session.objects.create(
            film=self.movie,
            auditorium=self.hall,
            date=timezone.localdate() + timedelta(days=30),
            time=time(19, 30),
            ticket_price="12.50",
        )

    def test_movie_search_and_genre_filters(self):
        response = self.client.get(
            "/api/movies/", {"search": "example", "genre": "Drama"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual([movie["id"] for movie in response.data], [self.movie.pk])

    def test_home_shows_movie_cards_sessions_and_booking_form(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CinemaHub · Drama")
        self.assertContains(response, "Example Movie")
        self.assertContains(response, "Available seat")
        self.assertContains(response, "Book ticket")

    def test_movie_release_year_must_match_release_date(self):
        response = self.admin_client.post(
            "/api/movies/",
            {
                "title": "Incorrect Year",
                "genre": self.genre.pk,
                "duration": "02:00:00",
                "release": "2020-01-01",
                "release_year": 2019,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("release_year", response.data)

    def test_public_can_read_movies_but_cannot_change_them(self):
        list_response = self.client.get("/api/movies/")
        create_response = self.client.post(
            "/api/movies/",
            {
                "title": "New Movie",
                "genre": self.genre.pk,
                "duration": "02:00:00",
                "release": "2020-01-01",
                "release_year": 2020,
            },
            format="json",
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(create_response.status_code, 403)
        self.assertEqual(Movie.objects.count(), 1)

    def test_admin_can_create_a_movie(self):
        response = self.admin_client.post(
            "/api/movies/",
            {
                "title": "New Movie",
                "genre": self.genre.pk,
                "duration": "02:00:00",
                "release": "2021-01-01",
                "release_year": 2021,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Movie.objects.count(), 2)

    def test_sessions_today_filters_by_requested_date(self):
        another_session = Session.objects.create(
            film=self.movie,
            auditorium=self.hall,
            date=self.session.date + timedelta(days=1),
            time=time(19, 30),
            ticket_price="12.50",
        )

        response = self.client.get(
            "/api/sessions/today/", {"date": self.session.date.isoformat()}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [session["id"] for session in response.data], [self.session.pk]
        )
        self.assertNotIn(
            another_session.pk, [session["id"] for session in response.data]
        )

    def test_sessions_today_rejects_invalid_date(self):
        response = self.client.get("/api/sessions/today/", {"date": "not-a-date"})

        self.assertEqual(response.status_code, 400)
        self.assertIn("date", response.data)

    def test_free_seats_counts_booked_tickets(self):
        Ticket.objects.create(
            customer_name="Customer One", show=self.session, seat_number=1
        )
        Ticket.objects.create(
            customer_name="Customer Two", show=self.session, seat_number=2
        )

        response = self.client.get(
            f"/api/sessions/{self.session.pk}/free-seats/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {"session": self.session.pk, "free_seats": 3},
        )

    def test_ticket_api_rejects_invalid_and_already_booked_seats(self):
        invalid_response = self.client.post(
            "/api/tickets/",
            {
                "customer_name": "Customer One",
                "show": self.session.pk,
                "seat_number": 6,
            },
            format="json",
        )
        self.assertEqual(invalid_response.status_code, 400)

        valid_payload = {
            "customer_name": "Customer One",
            "show": self.session.pk,
            "seat_number": 1,
        }
        valid_response = self.client.post(
            "/api/tickets/", valid_payload, format="json"
        )
        duplicate_response = self.client.post(
            "/api/tickets/", valid_payload, format="json"
        )

        self.assertEqual(valid_response.status_code, 201)
        self.assertEqual(duplicate_response.status_code, 400)
        self.assertEqual(Ticket.objects.count(), 1)

    def test_public_can_book_a_ticket_but_cannot_list_customers(self):
        list_response = self.client.get("/api/tickets/")
        create_response = self.client.post(
            "/api/tickets/",
            {
                "customer_name": "Customer One",
                "show": self.session.pk,
                "seat_number": 1,
            },
            format="json",
        )

        self.assertEqual(list_response.status_code, 403)
        self.assertEqual(create_response.status_code, 201)

    def test_hall_capacity_must_be_positive_and_session_price_nonnegative(self):
        hall_response = self.admin_client.post(
            "/api/halls/",
            {"hall_name": "Invalid Hall", "number_of_seats": 0},
            format="json",
        )
        session_response = self.admin_client.post(
            "/api/sessions/",
            {
                "film": self.movie.pk,
                "auditorium": self.hall.pk,
                "date": "2030-01-01",
                "time": "20:00:00",
                "ticket_price": "-1.00",
            },
            format="json",
        )

        self.assertEqual(hall_response.status_code, 400)
        self.assertEqual(session_response.status_code, 400)
