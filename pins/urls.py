from django.urls import path, register_converter

from . import views
from .converters import Year4Converter

register_converter(Year4Converter, "year4")

urlpatterns = [
    path("", views.home, name="home"),
    path("search/", views.search, name="search"),
    path("feedback/", views.feedback, name="feedback"),
    path("tag/<slug:tag_slug>/", views.tag_pins, name="tag"),
    path("upload/", views.upload_pin, name="upload"),
    path("pin/<int:pin_id>/", views.pin_detail, name="pin_detail"),
    path("pin/<int:pin_id>/like/", views.pin_like, name="pin_like"),
    path("p/<slug:pin_slug>/", views.pin_by_slug, name="pin_by_slug"),
    path("p/<slug:pin_slug>/like/", views.pin_like_slug, name="pin_like_slug"),
    path("board/<slug:board_slug>/", views.board, name="board"),
    path("archive/<year4:year>/", views.archive, name="archive"),
    path("legacy-home/", views.legacy_home_redirect, name="legacy_home"),
    path("debug/get/", views.debug_get, name="debug_get"),
]
