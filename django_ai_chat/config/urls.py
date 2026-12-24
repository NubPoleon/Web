from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('chat/', include('chat.urls')),
    path('', include('chat.urls')),  # чтобы страница открывалась и по /chat/, и по главному адресу /
]