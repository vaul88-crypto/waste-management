from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from .forms import UserLoginForm
from django.contrib.auth.decorators import login_required
from api.models import Readings, Dustbins


# LOGIN VIEW
def login_view(request):
    form = UserLoginForm(request.POST or None)

    if request.user.is_authenticated:
        return redirect('/dashboard')

    if form.is_valid():
        username = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('/dashboard')

    return render(request, 'login_form.html', {'form': form})


# DASHBOARD VIEW
@login_required(login_url='/login/')
def dashboard_view(request):

    latest_record = Readings.objects.raw(
        'SELECT * FROM api_readings WHERE (`recorded_on`) IN '
        '(SELECT MAX(`recorded_on`) FROM api_readings GROUP BY `dustbin_id`) '
        'ORDER BY dustbin_id ASC, recorded_on DESC'
    )

    filled = []
    empty = []

    for row in latest_record:
        level = int(row.level)   # ✅ FIXED
        filled.append(level)
        empty.append(100 - level)

    return render(request, 'dashboard/index.html', {
        'latest_record': latest_record,
        'filled': filled,
        'empty': empty
    })


# DETAILS VIEW
@login_required(login_url='/login/')
def details_view(request, dustbin_id):

    location_obj = Dustbins.objects.get(id=dustbin_id)

    get_record = Readings.objects.filter(
        dustbin_id=dustbin_id
    ).order_by('-recorded_on').first()   # ✅ FIXED

    if not get_record:
        return redirect('/dashboard')   # safety

    level = get_record.level
    empty = 100 - int(level)

    context = {
        'level': level,
        'dustbin_id': get_record.dustbin_id,
        'empty': empty,
        'recorded_on': get_record.recorded_on,
        'location': location_obj.location_name
    }

    return render(request, 'dashboard/details.html', context)


# LOGOUT VIEW
def logout_view(request):
    logout(request)
    return redirect('/login/')