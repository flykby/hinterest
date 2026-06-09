from django.contrib import admin
from django.utils.html import format_html

from .models import Board, Comment, Pin, Tag, UserProfile


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    list_display = ("slug", "title")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "favorite_board")
    raw_id_fields = ("user", "favorite_board")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("pin", "author", "text_preview", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "author__username", "pin__title")
    raw_id_fields = ("pin", "author")

    @admin.display(description="Текст")
    def text_preview(self, obj):
        return obj.text[:60]


@admin.register(Pin)
class PinAdmin(admin.ModelAdmin):
    save_on_top = True
    list_display = ("title", "pin_photo", "board", "display_author", "likes", "dislikes", "status", "created_at")
    list_filter = ("status", "board", "created_at", "tags")
    search_fields = ("title", "description", "author_name")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "pin_photo")
    filter_horizontal = ("tags",)
    fields = [
        "title",
        "slug",
        "description",
        "board",
        "image",
        "pin_photo",
        "author",
        "author_name",
        "tags",
        "likes",
        "dislikes",
        "status",
        "created_at",
    ]

    @admin.display(description="Автор")
    def display_author(self, obj):
        return obj.display_author

    @admin.display(description="Изображение")
    def pin_photo(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" style="border-radius:8px;">', obj.image.url)
        return "Без фото"
