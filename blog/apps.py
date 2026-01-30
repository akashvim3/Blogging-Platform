from django.apps import AppConfig

class BlogConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'blog'
    verbose_name = 'Blog Management'

    def ready(self):
        """Import signal handlers when app is ready"""
        try:
            import blog.signals
        except ImportError:
            pass
