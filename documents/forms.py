from django import forms
from .models import DocumentRequest

class DocumentRequestForm(forms.ModelForm):
    class Meta:
        model = DocumentRequest
        fields = [
            'name',
            'address',
            'contact',
            'document_type',
            'purpose',
        ]
