
FROM python:3.13-slim

# 2. Рабочая директория внутри контейнера
WORKDIR /main_panel

# 3. Копирование файлов зависимостей
COPY requirements.txt .

# 4. Выполнение команд на этапе СБОРКИ (создает новый слой образа)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Копирование остального исходного кода
COPY . .

# 6. Документирование порта (чисто информативно)
EXPOSE 8000

ENV PYTHONUNBUFFERED=1

# 7. Команда запуска при СТАРТЕ контейнера (только одна на Dockerfile)
CMD ["sh", "-c", "alembic upgrade head && uvicorn main:app --host 0.0.0.0 --port 8000"]

