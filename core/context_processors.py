from django.conf import settings


def padaria(request):
    return {"padaria": settings.PADARIA}
