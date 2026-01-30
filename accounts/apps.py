from django.apps import AppConfig

class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
    verbose_name = 'Account Management'

    def ready(self):
        """Import signal handlers when app is ready"""
        try:
            import accounts.signals
        except ImportError:
            pass
