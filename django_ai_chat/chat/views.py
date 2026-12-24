from django.shortcuts import render, redirect
from .models import Message
from .forms import ChatForm
from .services import ask_ai

def chat_view(request):
    if request.method == 'POST':
        form = ChatForm(request.POST)
        if form.is_valid():
            user_text = form.cleaned_data['user_text']
            
            # Получаем ответ от ИИ
            ai_text = ask_ai(user_text)
            
            # Сохраняем запрос и ответ в базу данных SQLite
            Message.objects.create(user_text=user_text, ai_text=ai_text)
            
            # Перенаправляем на страницу чата (паттерн POST-Redirect-GET)
            return redirect('chat')
    else:
        form = ChatForm()

    # Берем последние 10 сообщений из базы данных
    history = Message.objects.all()[:10]

    return render(request, 'index.html', {
        'form': form,
        'history': history,
    })