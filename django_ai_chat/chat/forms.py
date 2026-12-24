from django import forms

class ChatForm(forms.Form):
    user_text = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Введите ваш вопрос к ИИ...',
            'class': 'form-control'
        }),
        label="Ваш вопрос",
        max_length=1000
    )