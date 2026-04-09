import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Article",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=500)),
                ("url", models.URLField(unique=True)),
                ("source", models.CharField(max_length=200)),
                ("category", models.CharField(db_index=True, max_length=50)),
                ("published_at", models.DateTimeField(blank=True, db_index=True, null=True)),
                ("summary", models.TextField()),
                ("content_hash", models.CharField(db_index=True, max_length=64)),
            ],
        ),
        migrations.CreateModel(
            name="UserProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("username", models.CharField(max_length=150, unique=True)),
                ("telegram_chat_id", models.BigIntegerField(blank=True, null=True, unique=True)),
                ("telegram_link_code", models.CharField(blank=True, db_index=True, max_length=16, null=True)),
                ("telegram_link_expires_at", models.DateTimeField(blank=True, null=True)),
            ],
        ),
        migrations.CreateModel(
            name="TopicPreference",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category", models.CharField(max_length=50)),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE, related_name="preferences", to="news.userprofile"
                    ),
                ),
            ],
            options={"unique_together": {("user", "category")}},
        ),
        migrations.CreateModel(
            name="Favorite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "article",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorited_by", to="news.article"),
                ),
                (
                    "user",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorites", to="news.userprofile"),
                ),
            ],
            options={"unique_together": {("user", "article")}},
        ),
    ]
