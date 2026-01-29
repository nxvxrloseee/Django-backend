# Fitness API - Django REST Framework

Исправленная версия REST API для фитнес-центра на Django с генерацией отчётов.

## Требования

- Python 3.10+
- PostgreSQL 12+

## Установка

### 1. Создайте базу данных PostgreSQL

```bash
# Войдите в PostgreSQL
sudo -u postgres psql

# Создайте базу данных и пользователя
CREATE DATABASE ep0201_p;
CREATE USER python WITH PASSWORD 'python';
ALTER ROLE python SET client_encoding TO 'utf8';
ALTER ROLE python SET default_transaction_isolation TO 'read committed';
ALTER ROLE python SET timezone TO 'Europe/Moscow';
GRANT ALL PRIVILEGES ON DATABASE ep0201_p TO python;
\q
```

### 2. Установите зависимости

```bash
# Создайте виртуальное окружение
python -m venv venv

# Активируйте виртуальное окружение
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Установите зависимости
pip install -r requirements.txt
```

### 3. Примените миграции

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Создайте начальных пользователей

```bash
python manage.py create_initial_users
```

Будут созданы следующие пользователи:
- **Admin**: `admin` / `admin123`
- **Manager**: `manager` / `manager123`
- **Trainer**: `trainer` / `trainer123`

### 5. (Опционально) Скачайте шрифты для PDF

Для корректного отображения кириллицы в PDF скачайте шрифты DejaVu:

```bash
mkdir -p static/fonts
cd static/fonts

# Linux:
wget https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.tar.bz2
tar -xjf dejavu-fonts-ttf-2.37.tar.bz2
cp dejavu-fonts-ttf-2.37/ttf/DejaVuSans.ttf .
cp dejavu-fonts-ttf-2.37/ttf/DejaVuSans-Bold.ttf .
```

Или вручную скачайте файлы:
- DejaVuSans.ttf
- DejaVuSans-Bold.ttf

И поместите их в `static/fonts/`

### 6. Запустите сервер

```bash
python manage.py runserver
```

API будет доступен по адресу: `http://127.0.0.1:8000/`

## API Endpoints

### Аутентификация
- `POST /api/auth/login/` - Вход (получение JWT токена)
- `POST /api/auth/refresh/` - Обновление токена

### Основные ресурсы
- `GET/POST /api/clients/` - Клиенты
- `GET/POST /api/trainers/` - Тренеры
- `GET/POST /api/trainings/` - Тренировки
- `GET/POST /api/memberships/` - Абонементы
- `GET/POST /api/membership-types/` - Типы абонементов
- `GET/POST /api/payments/` - Платежи
- `GET/POST /api/halls/` - Залы
- `GET/POST /api/attendance/` - Посещаемость

### Отчёты (требуется аутентификация)
- `GET /api/reports/revenue/` - Финансовый отчёт
- `GET /api/reports/attendance/` - Отчёт по посещаемости
- `GET /api/reports/trainer_performance/` - Отчёт по тренерам
- `GET /api/reports/expiring_memberships/` - Истекающие абонементы

## Пример использования

### 1. Получение токена

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Ответ:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "role": "admin"
  }
}
```

### 2. Получение списка клиентов

```bash
curl -X GET http://127.0.0.1:8000/api/clients/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Создание клиента

```bash
curl -X POST http://127.0.0.1:8000/api/clients/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Иван",
    "surname": "Петров",
    "phone": "+79991234567",
    "email": "ivan@example.com",
    "birth_date": "1990-01-15"
  }'
```

### 4. Скачивание отчёта

```bash
curl -X GET http://127.0.0.1:8000/api/reports/revenue/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -o revenue_report.pdf
```

## Админ-панель Django

Доступна по адресу: `http://127.0.0.1:8000/admin/`

Войдите с учётными данными администратора:
- Логин: `admin`
- Пароль: `admin123`

## Решение проблем

### Ошибка "No active account found with the given credentials"

Эта ошибка возникала из-за неправильного сохранения пароля в модели User. В новой версии это исправлено.

**Решение:**
1. Удалите базу данных и пересоздайте её
2. Примените миграции заново
3. Создайте пользователей через management command

### Ошибка входа в админ-панель

Если не можете войти в админ-панель:

```bash
# Создайте суперпользователя вручную
python manage.py createsuperuser
```

### Проблемы с PostgreSQL подключением

Проверьте настройки в `backend/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'ep0201_p',
        'USER': 'python',
        'PASSWORD': 'python',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Структура проекта

```
fitness_api/
├── manage.py
├── requirements.txt
├── README.md
├── backend/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── api/
│   ├── __init__.py
│   ├── models.py          # Модели данных
│   ├── serializers.py     # Сериализаторы
│   ├── views.py           # Представления и отчёты
│   ├── urls.py            # URL маршруты
│   ├── permissions.py     # Права доступа
│   ├── admin.py           # Админ-панель
│   ├── tests.py           # Тесты
│   └── management/
│       └── commands/
│           └── create_initial_users.py
└── static/
    └── fonts/             # Шрифты для PDF
```

## Тестирование

```bash
# Запустить все тесты
python manage.py test

# Запустить тесты конкретного приложения
python manage.py test api
```

## Поддержка

Если возникли проблемы:
1. Проверьте, что PostgreSQL запущен
2. Убедитесь, что база данных создана
3. Проверьте, что все миграции применены
4. Убедитесь, что пользователи созданы

## Лицензия

MIT