from django import forms
from .models import CropClaim

class CropClaimForm(forms.ModelForm):
    CROP_CHOICES = [
        ('', 'Select a Crop'),
        ('wheat', 'Wheat'),
        ('rice', 'Rice'),
        ('corn', 'Corn'),
        ('soybean', 'Soybean'),
        ('cotton', 'Cotton'),
        ('cumin', 'Cumin (Jeera)'),
        ('bajra', 'Bajra (Pearl Millet)'),
        ('mustard', 'Mustard'),
        ('other', 'Other (Type Name)'),
    ]

    crop_type = forms.ChoiceField(
        choices=CROP_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_crop_type'})
    )
    
    custom_crop_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Crop Name', 'id': 'id_custom_crop_name'}),
        label="Custom Crop Name"
    )

    def __init__(self, *args, **kwargs):
        lang = kwargs.pop('lang', 'en')
        super().__init__(*args, **kwargs)
        if lang != 'en':
            from .translations import TRANSLATIONS
            lang_dict = TRANSLATIONS.get(lang, {})
            new_choices = []
            for val, label in self.fields['crop_type'].choices:
                translated_label = lang_dict.get(label, label)
                new_choices.append((val, translated_label))
            self.fields['crop_type'].choices = new_choices

    class Meta:
        model = CropClaim
        fields = ['crop_type', 'custom_crop_name', 'image']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

class CropAnalysisForm(forms.Form):
    crop_type = forms.ChoiceField(
        choices=CropClaimForm.CROP_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    image = forms.ImageField(widget=forms.FileInput(attrs={'class': 'form-control'}))