from django.shortcuts import render
from django.contrib.auth.models import User

def user_profile(request):
    user = request.user

    return render(request, "user_profile/profile.html", {
        "user": user
    })
