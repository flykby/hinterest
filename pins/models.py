from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from .upload_paths import unique_pin_upload


class Board(models.Model):
    slug = models.SlugField("Код доски", max_length=50, unique=True)
    title = models.CharField("Название", max_length=100)

    class Meta:
        verbose_name = "доска"
        verbose_name_plural = "доски"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Tag(models.Model):
    name = models.CharField("Название", max_length=50)
    slug = models.SlugField("Слаг", max_length=60, unique=True)

    class Meta:
        verbose_name = "тег"
        verbose_name_plural = "теги"
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """OneToOne: расширение профиля пользователя."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="пользователь",
    )
    bio = models.TextField("О себе", blank=True)
    favorite_board = models.ForeignKey(
        Board,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fans",
        verbose_name="любимая доска",
    )

    class Meta:
        verbose_name = "профиль"
        verbose_name_plural = "профили"

    def __str__(self):
        return f"Профиль {self.user.username}"


class Pin(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        PUBLISHED = "published", "Опубликован"

    class PublishedManager(models.Manager):
        """Пользовательский менеджер — только опубликованные пины."""

        def get_queryset(self):
            return super().get_queryset().filter(status=Pin.Status.PUBLISHED)

    title = models.CharField("Заголовок", max_length=120)
    slug = models.SlugField("Слаг", max_length=140, unique=True)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Изображение", upload_to=unique_pin_upload, blank=True)
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="pins",
        verbose_name="доска",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pins",
        verbose_name="автор (аккаунт)",
    )
    author_name = models.CharField("Автор (подпись)", max_length=80, default="гость")
    tags = models.ManyToManyField(Tag, blank=True, related_name="pins", verbose_name="теги")
    likes = models.PositiveIntegerField("Лайки", default=0)
    dislikes = models.PositiveIntegerField("Дизлайки", default=0)
    status = models.CharField(
        "Статус",
        max_length=12,
        choices=Status.choices,
        default=Status.PUBLISHED,
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        verbose_name = "пин"
        verbose_name_plural = "пины"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    @property
    def created_year(self):
        return self.created_at.year

    @property
    def display_author(self):
        if self.author_id:
            return self.author.username
        return self.author_name or "гость"

    def get_absolute_url(self):
        return reverse("pin_by_slug", kwargs={"pin_slug": self.slug})

    @staticmethod
    def make_unique_slug(title: str, pin_id=None) -> str:
        base = slugify(title, allow_unicode=True) or "pin"
        slug = base
        counter = 1
        while True:
            qs = Pin.objects.filter(slug=slug)
            if pin_id:
                qs = qs.exclude(pk=pin_id)
            if not qs.exists():
                return slug
            slug = f"{base}-{counter}"
            counter += 1


class Comment(models.Model):
    """Комментарий к пину (РГЗ)."""

    pin = models.ForeignKey(
        Pin,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="пин",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pin_comments",
        verbose_name="автор",
    )
    text = models.TextField("Текст", max_length=500)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "комментарий"
        verbose_name_plural = "комментарии"
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.author}: {self.text[:40]}"
