from django import forms
from .models import Profile


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'cols': 40,
                'class': 'form-textarea'
            }),
        }
        labels = {
            'bio': 'О себе',
            'avatar': 'Аватар',
        }