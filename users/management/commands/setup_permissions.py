"""Группы, разрешения и пользовательское permission: python manage.py setup_permissions"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from pins.models import Pin

User = get_user_model()


class Command(BaseCommand):
    help = "Создать группы, пользовательское разрешение и назначить права"

    def handle(self, *args, **options):
        user_ct = ContentType.objects.get_for_model(User)
        pin_ct = ContentType.objects.get_for_model(Pin)

        social_auth, _ = Permission.objects.get_or_create(
            codename="social_auth",
            content_type=user_ct,
            defaults={"name": "Авторизация через соцсети (учебное)"},
        )
        moderate_pins, _ = Permission.objects.get_or_create(
            codename="moderate_pins",
            content_type=pin_ct,
            defaults={"name": "Модерация пинов Hinterest"},
        )

        editors, _ = Group.objects.get_or_create(name="Редакторы")
        editors.permissions.set(
            Permission.objects.filter(
                codename__in=["add_pin", "change_pin", "view_pin"],
                content_type=pin_ct,
            )
        )

        moderators, _ = Group.objects.get_or_create(name="Модераторы")
        moderators.permissions.set(
            list(
                Permission.objects.filter(
                    codename__in=["add_pin", "change_pin", "delete_pin", "view_pin"],
                    content_type=pin_ct,
                )
            )
            + [moderate_pins]
        )

        demo = User.objects.filter(is_superuser=False).first()
        if demo:
            demo.user_permissions.add(moderate_pins)
            self.stdout.write(f"  + permission moderate_pins → {demo.username}")

        admin_user = User.objects.filter(is_superuser=True).first()
        if admin_user:
            admin_user.groups.add(moderators)
            self.stdout.write(f"  + группа Модераторы → {admin_user.username}")

        self.stdout.write(self.style.SUCCESS("Готово. Проверьте права в /admin/auth/"))
