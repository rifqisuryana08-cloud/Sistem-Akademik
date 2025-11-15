from django.core.management.base import BaseCommand
from django.conf import settings


default_username = 'admin'
default_email = 'admin@example.com'
default_password = 'Admin123!'


class Command(BaseCommand):
    help = 'Create initial superuser if it does not exist'

    def handle(self, *args, **options):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        username = default_username
        email = default_email
        password = default_password

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"Superuser '{username}' already exists"))
            user = User.objects.get(username=username)
        else:
            user = User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f"Created superuser '{username}'"))

        # create Admin profile if not exists
        from core.models import Admin as AdminProfile
        if not hasattr(user, 'admin_profile'):
            AdminProfile.objects.create(user=user)
            self.stdout.write(self.style.SUCCESS(f"Created Admin profile for '{username}'"))
        else:
            self.stdout.write(self.style.WARNING(f"Admin profile for '{username}' already exists"))
