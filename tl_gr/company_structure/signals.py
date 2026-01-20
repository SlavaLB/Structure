from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.auth import get_user_model

User = get_user_model()


@receiver(post_migrate)
def create_superuser(sender, **kwargs):

    # Создаем суперпользователя
    if sender.name == 'company_structure':
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@company.com',
                password='admin'
            )
            print("Суперпользователь login-admin, password-admin создан!")
