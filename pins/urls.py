from django.urls import path, register_converter

from . import views
from .converters import Year4Converter

register_converter(Year4Converter, "year4")

urlpatterns = [
    path("", views.PinListView.as_view(), name="home"),
    path("about/", views.AboutTemplateView.as_view(), name="about"),
    path("search/", views.PinSearchListView.as_view(), name="search"),
    path("feedback/", views.FeedbackPageView.as_view(), name="feedback"),
    path("tag/<slug:tag_slug>/", views.TagPinListView.as_view(), name="tag"),
    path("upload/", views.PinCreateView.as_view(), name="upload"),
    path("pin/<int:pin_id>/", views.PinRedirectByIdView.as_view(), name="pin_detail"),
    path("pin/<int:pin_id>/like/", views.PinLikeView.as_view(), name="pin_like"),
    path("p/<slug:pin_slug>/", views.PinDetailView.as_view(), name="pin_by_slug"),
    path("p/<slug:pin_slug>/like/", views.PinLikeView.as_view(), name="pin_like_slug"),
    path("pin/<int:pin_id>/dislike/", views.PinDislikeView.as_view(), name="pin_dislike"),
    path("p/<slug:pin_slug>/dislike/", views.PinDislikeView.as_view(), name="pin_dislike_slug"),
    path("p/<slug:pin_slug>/edit/", views.PinUpdateView.as_view(), name="pin_edit"),
    path("p/<slug:pin_slug>/delete/", views.PinDeleteView.as_view(), name="pin_delete"),
    path("board/<slug:board_slug>/", views.BoardPinListView.as_view(), name="board"),
    path("archive/<year4:year>/", views.ArchivePinListView.as_view(), name="archive"),
    path("legacy-home/", views.LegacyHomeRedirectView.as_view(), name="legacy_home"),
    path("debug/get/", views.DebugGetView.as_view(), name="debug_get"),
]
