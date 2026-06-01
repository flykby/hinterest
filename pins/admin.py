from django.contrib import admin

from .models import Board, Pin, Tag, UserProfile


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


@admin.register(Pin)
class PinAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "board", "display_author", "likes", "status", "created_at")
    list_filter = ("status", "board", "created_at", "tags")
    search_fields = ("title", "description", "author_name")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at",)
    filter_horizontal = ("tags",)

    @admin.display(description="Автор")
    def display_author(self, obj):
        return obj.display_author
