# owners/forms.py
from django import forms
from turfs.models import Turf

class TurfForm(forms.ModelForm):
    class Meta:
        model = Turf
        fields = [
            'name', 'location', 'description', 'sports',
            'price_per_hour', 'opening_time', 'closing_time', 'image'
        ]
        widgets = {
            'opening_time': forms.TimeInput(attrs={'type': 'time'}),
            'closing_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }