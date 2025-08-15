Асинхронное веб приложение в парадигме REST API.

### Используeмые технологии

- **Sanic** — веб-фреймворк
- **Flask-SQLAlchemy** — ORM для работы с базой данных
- **PostgreSQL** — база данных
- **Docker** — контейнеризация

## Запуск с использованием Docker Compose

1. Убедитесь, что Docker и Docker Compose установлены.
2. В корне проекта выполните:
```bash
docker-compose up --build
```
3. Примените миграции:
```bash
docker-compose exec app alembic upgrade head
```
4. Приложение доступно на http://localhost:8000

## Запуск без Docker
1. Убедитесь, что PostgreSQL установлена и запущена с настройками:

Пользователь: postgres<br>
Пароль: password<br>
База данных: docker_db<br>
Порт: 5432<br>

```bash
createdb -U postgres docker_db
```
2. Устанавливаем зависимости:

```bash
pip install -r requirements.txt
```
3. Примените миграции:

```bash
alembic upgrade head
```
4. Запустите приложение:

```bash
python app/main.py
```

Данные для входа по умолчанию созданные в миграции:

### Тестовый администратор:

Email: admin@test.com<br>
Password: admin123<br>
Account Balance: 5000.0<br>

### Тестовый пользователь:

Email: user@test.com<br>
Password: user123<br>
Account Balance: 1000.0<br>

## Тестирование API

Проверить работу эндпоинтов можно с помощью Postman, либо вручную через curl.

### Ручное тестирование с curl

#### Авторизация
```bash
# Вход пользователя
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@test.com","password":"user123"}'

# Вход администратора
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"admin123"}'
```

#### Пользовательские эндпоинты
```bash
# Получение информации о себе
curl -X GET http://localhost:8000/me \
  -H "Authorization: Bearer YOUR_TOKEN"

# Получение счетов
curl -X GET http://localhost:8000/me/accounts \
  -H "Authorization: Bearer YOUR_TOKEN"

# Получение платежей
curl -X GET http://localhost:8000/me/payments \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Административные эндпоинты
```bash
# Список всех пользователей (только админ)
curl -X GET http://localhost:8000/admin/users \
  -H "Authorization: Bearer ADMIN_TOKEN"

# Создание нового пользователя (только админ)
curl -X POST http://localhost:8000/admin/users \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"email":"newuser@test.com","password":"password123","full_name":"New User"}'
```

#### Webhook платежей
```bash
# Тест webhook (потребуется правильная подпись)
curl -X POST http://localhost:8000/webhook/payment \
  -H "Content-Type: application/json" \
  -d '{
      "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
      "user_id": 1,
      "account_id": 1,
      "amount": 100,
      "signature": "7b47e41efe564a062029da3367bde8844bea0fb049f894687cee5d57f2858bc8"
    }'
```
Трансакцию с другими значениями можно сгенерировать, запустив signature_generator:
```bash
python signature_generator.py
```

## Структура проекта

```commandline
 project/
├── alembic.ini
├── docker-compose.yaml
├── Dockerfile
├── requirements.txt
├── signature_generator.py    # Генератор трансакции
├── migrations/               # Миграции
│   ├── env.py
│   ├── versions/
│   │   └── xxxx_create_tables.py
├── app/
│   ├── __init__.py
│   ├── main.py               # Основной файл приложения (точка входа)
│   ├── config.py             # Конфигурация (настройки базы, JWT и т.д.)
│   ├── models.py             # Модели SQLAlchemy
│   ├── db.py                 # Настройка базы данных и сессий
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── utils.py          # Утилиты для авторизации (хеширование, JWT, декораторы)
│   │   └── routes.py         # Роуты для авторизации (/login)
│   ├── users/
│   │   ├── __init__.py
│   │   └── routes.py         # Роуты для пользователей (/me, /me/accounts, /me/payments)
│   ├── admin/
│   │   ├── __init__.py
│   │   └── routes.py         # Роуты для админов (/admin/users, ...)
│   └── webhook/
│       ├── __init__.py
│       └── routes.py         # Роут для вебхука (/webhook/payment)
```