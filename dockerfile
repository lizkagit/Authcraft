# 1. Берем официальный легкий образ Python
FROM python:3.10-slim

# 2. Устанавливаем рабочую папку внутри контейнера
WORKDIR /app

# 3. Копируем список зависимостей
COPY requirements.txt .

# 4. Устанавливаем библиотеки
# Вместо старой строки RUN pip...
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --retries 10 -r requirements.txt

# 5. Копируем все остальные файлы твоего проекта
COPY . .

# 6. Запускаем сервер
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]