from django.contrib import admin
from .models import PhotoMeta
@admin.register(PhotoMeta)
class PhotoMetaAdmin(admin.ModelAdmin):
    list_display = ('title','photographer','date_taken','created_at')
    search_fields = ('title','photographer','tags')
