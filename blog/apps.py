from django.apps import AppConfig

# blog app configuration
class BlogConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'blog'

    # connect signals
    def ready(self):
        import blog.signals
