from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()


class Command(BaseCommand):
    help = 'Create a default admin user if none exists.'

    def add_arguments(self, parser):
        parser.add_argument('--email', default='admin@sanad.local', help='Admin email')
        parser.add_argument('--password', default='admin12345', help='Admin password')
        parser.add_argument('--force', action='store_true', help='Update password if admin already exists')

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        force = options['force']

        admin = User.objects.filter(email=email).first()
        if admin:
            if force:
                admin.set_password(password)
                admin.role = User.Role.ADMIN
                admin.is_staff = True
                admin.is_superuser = True
                admin.is_active = True
                admin.save()
                self.stdout.write(self.style.SUCCESS(f'Updated existing admin: {email}'))
            else:
                self.stdout.write(self.style.WARNING(f'Admin already exists: {email} (use --force to reset password)'))
            return

        User.objects.create_superuser(email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f'Created admin: {email} / {password}'))
