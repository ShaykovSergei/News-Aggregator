from django.db import models
from django.utils import timezone


class UserProfile(models.Model):
    username = models.CharField(max_length=150, unique=True)
    telegram_chat_id = models.BigIntegerField(unique=True, null=True, blank=True)
    telegram_link_code = models.CharField(max_length=16, null=True, blank=True, db_index=True)
    telegram_link_expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "news_userprofile"

    def __str__(self):
        return self.username

    @property
    def is_telegram_link_code_active(self) -> bool:
        return bool(
            self.telegram_link_code
            and self.telegram_link_expires_at
            and self.telegram_link_expires_at > timezone.now()
        )
