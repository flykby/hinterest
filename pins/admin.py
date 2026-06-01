from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html

from .models import Board, Pin, Tag, UserProfile


# --- Пользовательский фильтр (лаб. 9, п. 9) ---


class PinLikesFilter(admin.SimpleListFilter):
    title = "лайки"
    parameter_name = "likes_range"

    def lookups(self, request, model_admin):
        return [
            ("popular", "10 и более"),
            ("few", "меньше 5"),
            ("zero", "без лайков"),
        ]

    def queryset(self, request, queryset):
        if self.value() == "popular":
            return queryset.filter(likes__gte=10)
        if self.value() == "few":
            return queryset.filter(likes__lt=5)
        if self.value() == "zero":
            return queryset.filter(likes=0)
        return queryset


# --- Доски ---


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "pin_count")
    list_editable = ("slug",)
    search_fields = ("title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("title",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_pin_count=Count("pins"))

    @admin.display(description="Пинов", ordering="_pin_count")
    def pin_count(self, obj):
        return obj._pin_count


# --- Теги ---


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "usage_count")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("name",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_usage_count=Count("pins"))

    @admin.display(description="Использований", ordering="_usage_count")
    def usage_count(self, obj):
        return obj._usage_count


# --- Профили ---


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "favorite_board", "bio_short")
    list_filter = ("favorite_board",)
    search_fields = ("user__username", "bio")
    raw_id_fields = ("user", "favorite_board")

    fieldsets = (
        (None, {"fields": ("user", "favorite_board")}),
        ("Дополнительно", {"fields": ("bio",)}),
    )

    @admin.display(description="О себе")
    def bio_short(self, obj):
        if not obj.bio:
            return "—"
        return obj.bio[:60] + ("…" if len(obj.bio) > 60 else "")


# --- Пины ---


@admin.register(Pin)
class PinAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "board",
        "display_author",
        "short_description",
        "likes",
        "is_popular",
        "has_image",
        "status",
        "created_at",
    )
    list_display_links = ("title", "slug")
    list_editable = ("likes", "status")
    list_filter = ("status", "board", PinLikesFilter, "created_at", "tags")
    search_fields = ("title", "slug", "description", "author_name", "tags__name")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "preview_image")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    filter_horizontal = ("tags",)
    raw_id_fields = ("board", "author")
    actions = ("publish_pins", "make_draft", "reset_likes")

    fieldsets = (
        ("Основное", {"fields": ("title", "slug", "description", "board", "status")}),
        (
            "Медиа",
            {
                "fields": ("image", "preview_image"),
            },
        ),
        ("Автор", {"fields": ("author", "author_name")}),
        ("Теги и метрики", {"fields": ("tags", "likes", "created_at")}),
    )

    @admin.display(description="Автор")
    def display_author(self, obj):
        return obj.display_author

    @admin.display(description="Описание")
    def short_description(self, obj):
        text = obj.description or ""
        return text[:50] + ("…" if len(text) > 50 else "") or "—"

    @admin.display(description="Популярный", boolean=True)
    def is_popular(self, obj):
        return obj.likes >= 10

    @admin.display(description="Фото", boolean=True)
    def has_image(self, obj):
        return bool(obj.image)

    @admin.display(description="Превью")
    def preview_image(self, obj):
        if not obj.image:
            return "—"
        return format_html('<img src="{}" style="max-height:120px;border-radius:8px;">', obj.image.url)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("board", "author").prefetch_related("tags")

    @admin.action(description="Опубликовать выбранные пины")
    def publish_pins(self, request, queryset):
        updated = queryset.update(status=Pin.Status.PUBLISHED)
        self.message_user(request, f"Опубликовано пинов: {updated}.")

    @admin.action(description="В черновики")
    def make_draft(self, request, queryset):
        updated = queryset.update(status=Pin.Status.DRAFT)
        self.message_user(request, f"Переведено в черновики: {updated}.")

    @admin.action(description="Обнулить лайки")
    def reset_likes(self, request, queryset):
        updated = queryset.update(likes=0)
        self.message_user(request, f"Лайки обнулены у {updated} пин(ов).")
