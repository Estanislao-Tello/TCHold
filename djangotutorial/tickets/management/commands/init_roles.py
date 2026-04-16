from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Crea los grupos base del sistema de tickets."

    def handle(self, *args, **options):
        # get_or_create hace el comando idempotente:
        # lo puedes correr varias veces sin duplicar grupos.
        roles = ["administrador", "agente", "cliente"]
        for role in roles:
            Group.objects.get_or_create(name=role)
        self.stdout.write(self.style.SUCCESS("Roles base creados/validados."))
