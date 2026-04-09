from django.core.management.base import BaseCommand

from apps.bot.commands import run_bot_command


class Command(BaseCommand):
    help = "Run Telegram bot"

    def handle(self, *args, **options):
        run_bot_command()
