from apps.news.services import refresh_categories


def fetch_and_save_news(categories):
    return refresh_categories(categories)
