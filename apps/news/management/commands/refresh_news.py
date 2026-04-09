from django.core.management.base import BaseCommand

from apps.news.models import TopicPreference
from apps.news.services import CATEGORY_FEEDS, refresh_categories


class Command(BaseCommand):
    help = "Refresh news by categories. Use --all for all categories."

    def add_arguments(self, parser):
        parser.add_argument("--all", action="store_true", help="Refresh all supported categories")
        parser.add_argument("--categories", nargs="*", help="Specific categories to refresh")

    def handle(self, *args, **options):
        if options["all"]:
            categories = list(CATEGORY_FEEDS.keys())
        elif options["categories"]:
            categories = [c for c in options["categories"] if c in CATEGORY_FEEDS]
        else:
            categories = sorted(set(TopicPreference.objects.values_list("category", flat=True)))

        if not categories:
            self.stdout.write(self.style.WARNING("No categories to refresh."))
            return

        added = refresh_categories(categories)
        self.stdout.write(self.style.SUCCESS(f"Refresh completed. New articles: {added}"))
