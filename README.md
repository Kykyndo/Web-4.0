# Web 4.0 — Django + Docker + PostgreSQL

## Быстрый запуск

1. Установите Docker Desktop
2. Создайте .env на основе .env.example
3. Выполните:

docker-compose up --build

4. Миграции:
docker-compose exec web python manage.py migrate

5. Откройте http://localhost:8000
