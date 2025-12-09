from django.db import models
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError

class PhotoMeta(models.Model):
    title = models.CharField('Название', max_length=200)
    photographer = models.CharField('Фотограф', max_length=200, blank=True)
    date_taken = models.DateField('Дата съёмки', null=True, blank=True)
    location = models.CharField('Место', max_length=200, blank=True)
    tags = models.CharField('Теги', max_length=500, blank=True, help_text='Через запятую')
    camera = models.CharField('Камера', max_length=200, blank=True)
    resolution = models.CharField('Разрешение', max_length=100, blank=True)
    license = models.CharField('Лицензия', max_length=200, blank=True)
    source_url = models.URLField('Источник (URL)', blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Метаданные фотографии'
        verbose_name_plural = 'Метаданные фотографий'
        indexes = [
            models.Index(fields=['title']),
            models.Index(fields=['photographer']),
        ]

    def __str__(self):
        return f"{self.title} ({self.photographer or '—'})"
