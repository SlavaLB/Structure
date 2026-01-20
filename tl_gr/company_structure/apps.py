from django.apps import AppConfig
from django.db.models.signals import post_migrate  # noqa
from django.dispatch import receiver  # noqa
from django.contrib.auth import get_user_model  # noqa


class CompanyStructureConfig(AppConfig):
    name = 'company_structure'
    verbose_name = 'Структура компании'

    def ready(self):
        from .signals import create_superuser  # noqa
