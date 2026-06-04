from django.core.management.base import BaseCommand
from django.utils.text import slugify
from store.models import Category

class Command(BaseCommand):
    help = 'Seed default categories'

    def handle(self, *args, **kwargs):
        categories = [
            ('iPhone',      'iphone',      'bi-phone'),
            ('iPad',        'ipad',        'bi-tablet'),
            ('Laptop',      'laptop',      'bi-laptop'),
            ('Game System', 'game_system', 'bi-controller'),
            ('PlayStation', 'playstation', 'bi-joystick'),
            ('MacBook',     'macbook',     'bi-laptop'),
            ('MacBook Air', 'macbook_air', 'bi-laptop'),
            ('Accessory',   'accessory',   'bi-headphones'),
            ('Other',       'other',       'bi-box'),
        ]

        for name, cat_type, icon in categories:
            obj, created = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={
                    'name':          name,
                    'category_type': cat_type,
                    'icon':          icon,
                }
            )
            status = self.style.SUCCESS('Created') if created else self.style.WARNING('Already exists')
            self.stdout.write(f"{status}: {obj.name}")

        self.stdout.write(self.style.SUCCESS(f'\nDone! {Category.objects.count()} categories total.'))
