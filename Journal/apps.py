from django.apps import AppConfig


class JournalConfig(AppConfig):
    name = 'Journal'

    def ready(self):
        from . import signals