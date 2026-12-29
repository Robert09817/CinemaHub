from rest_framework import routers

from .views import (
    GenreViewSet,
    HallViewSet,
    MovieViewSet,
    SessionViewSet,
    TicketViewSet,
)


router = routers.DefaultRouter()
router.register(r"genres", GenreViewSet)
router.register(r"movies", MovieViewSet)
router.register(r"halls", HallViewSet)
router.register(r"sessions", SessionViewSet)
router.register(r"tickets", TicketViewSet)

urlpatterns = router.urls