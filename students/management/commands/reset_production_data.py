from django.apps import apps
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from students.models import UserProfile


class Command(BaseCommand):
    help = "Delete test/domain data while preserving Django superusers."

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Confirm that production data should be reset.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if not options["confirm"]:
            raise CommandError(
                "Refusing to reset data without --confirm."
            )

        superuser_ids = list(
            User.objects.filter(is_superuser=True).values_list("pk", flat=True)
        )
        if not superuser_ids:
            raise CommandError(
                "No Django superuser exists; refusing to reset production data."
            )

        app_config = apps.get_app_config("students")
        for model in reversed(list(app_config.get_models())):
            if model is UserProfile:
                model.objects.exclude(user_id__in=superuser_ids).delete()
            else:
                model.objects.all().delete()

        User.objects.filter(is_superuser=False).delete()
        LogEntry.objects.all().delete()
        Session.objects.all().delete()

        for superuser in User.objects.filter(pk__in=superuser_ids):
            UserProfile.objects.update_or_create(
                user=superuser,
                defaults={
                    "role": "Admin",
                    "registration_status": "Approved",
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Production data reset complete. "
                f"Preserved {len(superuser_ids)} superuser account(s)."
            )
        )
