from django.db import models


class TopicPreference(models.Model):
    user = models.ForeignKey("users.UserProfile", on_delete=models.CASCADE, related_name="preferences")
    category = models.CharField(max_length=50)

    class Meta:
        unique_together = ("user", "category")


class Article(models.Model):
    title = models.CharField(max_length=500)
    url = models.URLField(unique=True)
    source = models.CharField(max_length=200)
    category = models.CharField(max_length=50, db_index=True)
    published_at = models.DateTimeField(null=True, blank=True, db_index=True)
    summary = models.TextField()
    content_hash = models.CharField(max_length=64, db_index=True)


class Favorite(models.Model):
    user = models.ForeignKey("users.UserProfile", on_delete=models.CASCADE, related_name="favorites")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="favorited_by")

    class Meta:
        unique_together = ("user", "article")
