from django.contrib.auth.models import User
from django.db import models
import os

def avatar_upload_path(instance, filename):
    return f"avatars/user_{instance.user.pk}/{filename}"



class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)

    avatar = models.ImageField(
        upload_to=avatar_upload_path,
        blank=True,
        null=True,
        verbose_name="Аватар"
    )

    def __str__(self):
        return f"Профиль пользователя {self.user.username}"