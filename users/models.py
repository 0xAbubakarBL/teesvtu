import secrets
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator
from django.core.files.storage import default_storage
from django.contrib.auth import get_user_model
from datetime import datetime
import os

class CustomUser(AbstractUser):
    def image_upload_to(self, instance=None):
        if instance:
            return os.path.join("Users", self.username, instance)
        return None

    email = models.EmailField(verbose_name="Email", null=True, unique=True)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(default="default/image.jpg", upload_to='profile_picture', blank=True)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    dark_mode = models.BooleanField(default=False)

    def __str__(self):
        return self.username
        
class SettingsManager(models.Manager):
    def get_or_create_settings(self):
        # Try to get the existing settings instance, or create a new one if it doesn't exist
        settings, created = self.get_or_create(pk=1)
        return settings

class Settings(models.Model):
    site_name = models.CharField(max_length=100, default="Site Name", verbose_name='Site Name')
    site_description = models.TextField(default="Site Description", verbose_name='Site Description')
    email_notification_enabled = models.BooleanField(default=True, verbose_name='Enable Email Notifications')
    smtp_server = models.CharField(max_length=100, blank=True, null=True, verbose_name='SMTP Server')
    smtp_port = models.PositiveIntegerField(blank=True, null=True, verbose_name='SMTP Port')
    smtp_username = models.CharField(max_length=100, blank=True, null=True, verbose_name='SMTP Username')
    smtp_password = models.CharField(max_length=100, blank=True, null=True, verbose_name='SMTP Password')

    objects = SettingsManager()

    def __str__(self):
        return self.site_name

    class Meta:
        verbose_name = 'Settings'
        verbose_name_plural = 'Settings'

    def save(self, *args, **kwargs):
        self.pk = 1
        super(Settings, self).save(*args, **kwargs)