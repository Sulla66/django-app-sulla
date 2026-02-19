from django import forms

from shopapp.models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "name", "price", "description", "discount", "preview"

    images = forms.ImageField(
        widget=forms.ClearableFileInput(),
    )

class CSVImportForm(forms.Form):
    csv_file = forms.FileField()


class ImportOrdersForm(forms.Form):
    file = forms.FileField(
        label="Выберите файл (CSV, JSON или XML)",
        help_text="Файл должен содержать данные для создания заказов"
    )
    file_type = forms.ChoiceField(
        choices=[('csv', 'CSV'), ('json', 'JSON'), ('xml', 'XML')],
        label="Тип файла",
        initial='csv'
    )