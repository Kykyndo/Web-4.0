from django import forms
from datetime import date
EXPORT_CHOICES = [('json','JSON'),('xml','XML')]
DEST_CHOICES = [('file','Файл'),('db','База данных')]
class PhotoMetaForm(forms.Form):
    title = forms.CharField(label='Название', max_length=200, required=True)
    photographer = forms.CharField(label='Фотограф', max_length=200, required=False)
    date_taken = forms.DateField(label='Дата съёмки', required=False, widget=forms.DateInput(attrs={'type':'date'}))
    location = forms.CharField(label='Место', max_length=200, required=False)
    tags = forms.CharField(label='Теги (через запятую)', required=False)
    camera = forms.CharField(label='Камера', max_length=200, required=False)
    resolution = forms.CharField(label='Разрешение', max_length=100, required=False)
    license = forms.CharField(label='Лицензия', max_length=200, required=False)
    source_url = forms.URLField(label='Источник (URL)', required=False)
    photo_file = forms.ImageField(label='Фотография', required=False)
    save_destination = forms.ChoiceField(label='Куда сохранить', choices=DEST_CHOICES, initial='file')
    export_format = forms.ChoiceField(label='Формат файла', choices=EXPORT_CHOICES, initial='json')
    def clean_date_taken(self):
        dt = self.cleaned_data.get('date_taken')
        if dt and dt > date.today():
            raise forms.ValidationError('Дата не может быть в будущем')
        return dt
