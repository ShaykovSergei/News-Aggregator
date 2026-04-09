import logging
from datetime import time

from django.conf import settings
from django.utils import timezone
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from apps.news.models import Article, TopicPreference
from apps.news.services import CATEGORY_FEEDS, refresh_categories
from apps.users.models import UserProfile

logger = logging.getLogger(__name__)


def ensure_user(chat_id: int) -> UserProfile:
    username = f"tg_{chat_id}"
    user, _ = UserProfile.objects.get_or_create(username=username)
    user.telegram_chat_id = chat_id
    user.save(update_fields=["telegram_chat_id"])
    return user


def get_bound_or_fallback_user(chat_id: int) -> UserProfile:
    bound = UserProfile.objects.filter(telegram_chat_id=chat_id).first()
    if bound:
        return bound
    return ensure_user(chat_id)


def build_digest(user: UserProfile) -> str:
    categories = list(TopicPreference.objects.filter(user=user).values_list("category", flat=True))
    if not categories:
        return "У вас нет выбранных категорий. Используйте /topics technology,science"
    refresh_categories(categories)
    articles = Article.objects.filter(category__in=categories).order_by("-published_at", "-id")[:8]
    if not articles:
        return "Пока не удалось получить новости."
    lines = ["Ваша ежедневная сводка:"]
    for article in articles:
        lines.append(f"- [{article.category}] {article.title}\n  {article.summary}\n  {article.url}")
    return "\n".join(lines)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_bound_or_fallback_user(update.effective_chat.id)
    await update.message.reply_text(
        f"Привет! Ваш профиль: {user.username}\n"
        "Команды:\n"
        "/link ABC123 - привязать веб-аккаунт\n"
        "/topics technology,science\n"
        "/digest"
    )


async def cmd_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if not context.args:
        await update.message.reply_text("Использование: /link ABC123")
        return
    code = context.args[0].strip().upper()
    profile = UserProfile.objects.filter(telegram_link_code=code).first()
    if not profile:
        await update.message.reply_text("Код не найден. Сгенерируйте новый код в веб-приложении.")
        return
    if not profile.telegram_link_expires_at or profile.telegram_link_expires_at <= timezone.now():
        await update.message.reply_text("Код истек. Сгенерируйте новый код в веб-приложении.")
        return

    UserProfile.objects.filter(telegram_chat_id=chat_id).exclude(id=profile.id).update(telegram_chat_id=None)
    profile.telegram_chat_id = chat_id
    profile.telegram_link_code = None
    profile.telegram_link_expires_at = None
    profile.save(update_fields=["telegram_chat_id", "telegram_link_code", "telegram_link_expires_at"])
    await update.message.reply_text(f"Готово! Чат привязан к аккаунту {profile.username}.")


async def cmd_topics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_bound_or_fallback_user(update.effective_chat.id)
    if not context.args:
        selected = list(TopicPreference.objects.filter(user=user).values_list("category", flat=True))
        await update.message.reply_text(
            "Текущие категории: " + (", ".join(selected) if selected else "не выбраны") + f"\nДоступно: {', '.join(CATEGORY_FEEDS)}"
        )
        return
    raw = " ".join(context.args).replace(" ", "")
    topics = [x for x in raw.split(",") if x in CATEGORY_FEEDS]
    if not topics:
        await update.message.reply_text(f"Не распознаны категории. Доступно: {', '.join(CATEGORY_FEEDS)}")
        return
    TopicPreference.objects.filter(user=user).delete()
    TopicPreference.objects.bulk_create([TopicPreference(user=user, category=topic) for topic in topics])
    await update.message.reply_text("Категории обновлены: " + ", ".join(topics))


async def cmd_digest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_bound_or_fallback_user(update.effective_chat.id)
    await update.message.reply_text(build_digest(user), disable_web_page_preview=True)


async def run_daily_digest(context: ContextTypes.DEFAULT_TYPE):
    for user in UserProfile.objects.exclude(telegram_chat_id__isnull=True):
        try:
            await context.bot.send_message(user.telegram_chat_id, build_digest(user), disable_web_page_preview=True)
        except Exception as exc:
            logger.warning("Failed to send digest to %s: %s", user.telegram_chat_id, exc)


async def run_bot():
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        logger.info("TELEGRAM_BOT_TOKEN is not set. Bot disabled.")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("link", cmd_link))
    app.add_handler(CommandHandler("topics", cmd_topics))
    app.add_handler(CommandHandler("digest", cmd_digest))
    app.job_queue.run_daily(run_daily_digest, time=time(hour=9, minute=0))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
