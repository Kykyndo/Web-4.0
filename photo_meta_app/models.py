from django.db import models

class PhotoMeta(models.Model):
    title = models.CharField(max_length=200)
    photographer = models.CharField(max_length=200, blank=True)
    date_taken = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    tags = models.TextField(blank=True)
    camera = models.CharField(max_length=200, blank=True)
    resolution = models.CharField(max_length=100, blank=True)
    license = models.CharField(max_length=200, blank=True)
    source_url = models.URLField(blank=True)
    file_size = models.CharField(max_length=50, blank=True)
    photo_name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('title','photographer','date_taken')

    def __str__(self):
        return f"{self.title} ({self.photographer})"
