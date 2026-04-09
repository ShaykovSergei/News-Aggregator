from django.contrib import admin

from apps.news.models import Article, Favorite, TopicPreference

admin.site.register(TopicPreference)
admin.site.register(Article)
admin.site.register(Favorite)
