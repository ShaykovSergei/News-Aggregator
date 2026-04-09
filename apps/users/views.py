from django.http import JsonResponse


def health_users(_request):
    return JsonResponse({"users": "ok"})
