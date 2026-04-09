from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name="UserProfile",
                    fields=[
                        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                        ("username", models.CharField(max_length=150, unique=True)),
                        ("telegram_chat_id", models.BigIntegerField(blank=True, null=True, unique=True)),
                        ("telegram_link_code", models.CharField(blank=True, db_index=True, max_length=16, null=True)),
                        ("telegram_link_expires_at", models.DateTimeField(blank=True, null=True)),
                    ],
                    options={"db_table": "news_userprofile"},
                )
            ],
        )
    ]
