from django.core.management.base import BaseCommand
from core.services import analyse_popular_items

class Command(BaseCommand):
    help = 'Calculate popular items based on orders'

    def handle(self, *args, **options):
        analyse_popular_items(days=7)
        self.stdout.write(self.style.SUCCESS(f'Analysed popular items - Done'))   