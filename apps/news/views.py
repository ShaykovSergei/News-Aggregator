import secrets
from datetime import timedelta

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpRequest, HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from apps.news.models import Article, Favorite, TopicPreference
from apps.users.models import UserProfile
from apps.news.services import CATEGORY_FEEDS, refresh_categories


def get_or_create_profile(username: str) -> UserProfile:
    user, _ = UserProfile.objects.get_or_create(username=username)
    return user


@require_GET
@login_required
def home(request: HttpRequest):
    profile = get_or_create_profile(request.user.username)
    selected = list(TopicPreference.objects.filter(user=profile).values_list("category", flat=True))
    return render(
        request,
        "index.html",
        {
            "username": request.user.username,
            "categories": list(CATEGORY_FEEDS.keys()),
            "selected_categories": selected,
        },
    )


@require_GET
@login_required
def telegram_settings(request: HttpRequest):
    profile = get_or_create_profile(request.user.username)
    return render(request, "telegram_settings.html", {"profile": profile})


@require_POST
@login_required
def telegram_generate_code(request: HttpRequest):
    profile = get_or_create_profile(request.user.username)
    profile.telegram_link_code = secrets.token_hex(3).upper()
    profile.telegram_link_expires_at = timezone.now() + timedelta(minutes=15)
    profile.save(update_fields=["telegram_link_code", "telegram_link_expires_at"])
    return redirect("telegram_settings")


@require_POST
@login_required
def telegram_unlink(request: HttpRequest):
    profile = get_or_create_profile(request.user.username)
    profile.telegram_chat_id = None
    profile.telegram_link_code = None
    profile.telegram_link_expires_at = None
    profile.save(update_fields=["telegram_chat_id", "telegram_link_code", "telegram_link_expires_at"])
    return redirect("telegram_settings")


def register(request: HttpRequest):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            get_or_create_profile(user.username)
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@require_POST
@login_required
def preferences(request: HttpRequest):
    user = get_or_create_profile(request.user.username)
    categories = request.POST.getlist("categories")
    valid = [x for x in categories if x in CATEGORY_FEEDS]
    TopicPreference.objects.filter(user=user).delete()
    TopicPreference.objects.bulk_create([TopicPreference(user=user, category=cat) for cat in valid])
    return JsonResponse({"ok": True, "categories": valid})


@require_POST
@login_required
def refresh(request: HttpRequest):
    user = get_or_create_profile(request.user.username)
    categories = list(TopicPreference.objects.filter(user=user).values_list("category", flat=True))
    if not categories:
        return JsonResponse({"detail": "Сначала выберите категории."}, status=400)
    added = refresh_categories(categories)
    return JsonResponse({"ok": True, "added": added})


@require_GET
@login_required
def api_news(request: HttpRequest):
    user = get_or_create_profile(request.user.username)
    category = request.GET.get("category")
    favorites_only = request.GET.get("favorites_only") == "true"
    query = Article.objects.all().order_by("-published_at", "-id")
    if category:
        query = query.filter(category=category)
    articles = list(query[:30])
    favorite_ids = set(Favorite.objects.filter(user=user).values_list("article_id", flat=True))
    payload = [
        {
            "id": a.id,
            "title": a.title,
            "url": a.url,
            "source": a.source,
            "category": a.category,
            "summary": a.summary,
            "is_favorite": a.id in favorite_ids,
        }
        for a in articles
    ]
    if favorites_only:
        payload = [x for x in payload if x["is_favorite"]]
    return JsonResponse(payload, safe=False)


@require_POST
@login_required
def toggle_favorite(request: HttpRequest):
    article_id = request.POST.get("article_id")
    if not article_id:
        return HttpResponseBadRequest("article_id is required")
    user = get_or_create_profile(request.user.username)
    try:
        article = Article.objects.get(id=int(article_id))
    except Article.DoesNotExist:
        return JsonResponse({"detail": "Новость не найдена."}, status=404)
    obj = Favorite.objects.filter(user=user, article=article).first()
    if obj:
        obj.delete()
        return JsonResponse({"ok": True, "is_favorite": False})
    Favorite.objects.create(user=user, article=article)
    return JsonResponse({"ok": True, "is_favorite": True})
