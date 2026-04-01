"""Create a sample ChaosConfig (20%% delay prob, 10%% fail, 1–3s delay)."""

from django.core.management.base import BaseCommand

from chaos.models import ChaosConfig


class Command(BaseCommand):
    help = "Insert example chaos config (inactive until you enable in admin)."

    def handle(self, *args, **options) -> None:
        obj, created = ChaosConfig.objects.get_or_create(
            id=1,
            defaults={
                "delay_probability": 0.2,
                "failure_probability": 0.1,
                "min_delay": 1.0,
                "max_delay": 3.0,
                "is_active": False,
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created ChaosConfig id=1 (inactive)."))
        else:
            self.stdout.write("ChaosConfig id=1 already exists.")
