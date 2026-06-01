from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Board(models.Model):
    slug = models.SlugField("Код доски", max_length=50, unique=True)
    title = models.CharField("Название", max_length=100)

    class Meta:
        verbose_name = "доска"
        verbose_name_plural = "доски"
        ordering = ["title"]

    def __str__(self):
        return self.title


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
    image = models.ImageField("Изображение", upload_to="pins/", blank=True)
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="pins",
        verbose_name="доска",
    )
    author_name = models.CharField("Автор", max_length=80, default="гость")
    likes = models.PositiveIntegerField("Лайки", default=0)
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
