from django.db import models

class Message(models.Model):
    user_text = models.TextField(verbose_name="Вопрос пользователя")
    ai_text = models.TextField(verbose_name="Ответ ИИ")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время")

    class Meta:
        ordering = ['-created_at']  # Новые сообщения будут сверху

    def __str__(self):
        return f"Запрос от {self.created_at.strftime('%Y-%m-%d %H:%M')}"