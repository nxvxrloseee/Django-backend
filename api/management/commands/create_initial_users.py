from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from api.models import Trainer

User = get_user_model()


class Command(BaseCommand):
    help = 'Create initial users and data'

    def handle(self, *args, **kwargs):
        # Create superuser (admin)
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123',
                role='admin'
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created admin user: admin/admin123'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))

        # Create trainer account
        if not Trainer.objects.filter(phone='+79990000000').exists():
            trainer = Trainer.objects.create(
                name='Иван',
                surname='Иванов',
                secondname='Петрович',
                specialization='Фитнес',
                phone='+79990000000'
            )

            if not User.objects.filter(username='trainer').exists():
                User.objects.create_user(
                    username='trainer',
                    email='trainer@example.com',
                    password='trainer123',
                    role='trainer',
                    trainer=trainer
                )
                self.stdout.write(self.style.SUCCESS(f'✓ Created trainer user: trainer/trainer123'))
        else:
            self.stdout.write(self.style.WARNING('Trainer already exists'))

        # Create manager account
        if not User.objects.filter(username='manager').exists():
            User.objects.create_user(
                username='manager',
                email='manager@example.com',
                password='manager123',
                role='manager',
                is_staff=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created manager user: manager/manager123'))
        else:
            self.stdout.write(self.style.WARNING('Manager user already exists'))

        self.stdout.write(self.style.SUCCESS('\n=== Setup Complete ==='))
        self.stdout.write('Available accounts:')
        self.stdout.write('  Admin:   username=admin    password=admin123')
        self.stdout.write('  Manager: username=manager  password=manager123')
        self.stdout.write('  Trainer: username=trainer  password=trainer123')