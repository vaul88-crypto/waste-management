from django.shortcuts import redirect
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from .models import Readings


@require_POST
def add_entry(request, id, level):
    try:
        level = int(level)

        if level < 0 or level > 100:
            return HttpResponse("Invalid level", status=400)

        Readings.objects.create(
            dustbin_id=id,
            level=level
        )

        return HttpResponse("Data saved", status=201)

    except ValueError:
        return HttpResponse("Invalid input", status=400)