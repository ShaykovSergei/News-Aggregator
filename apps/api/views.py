from django.http import JsonResponse


def health_api(_request):
    return JsonResponse({"api": "ok"})
