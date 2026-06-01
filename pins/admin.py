from django.contrib import admin

from .models import Board, Pin


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
  list_display = ("slug", "title")
  prepopulated_fields = {"slug": ("title",)}


@admin.register(Pin)
class PinAdmin(admin.ModelAdmin):
  list_display = ("title", "slug", "board", "author_name", "likes", "status", "created_at")
  list_filter = ("status", "board", "created_at")
  search_fields = ("title", "description", "author_name")
  prepopulated_fields = {"slug": ("title",)}
  readonly_fields = ("created_at",)
