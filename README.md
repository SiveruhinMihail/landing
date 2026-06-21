# DevLanding API — тестовое задание

Бэкенд-сервис для лендинг-презентации разработчика с REST API, AI-интеграцией и административной панелью для демонстрации возможностей.

## 📌 Стек технологий

- **Backend:** Python 3.11+, FastAPI (роутинг, валидация, OpenAPI), Uvicorn (ASGI-сервер)
- **База данных:** SQLite (встроенная, без ORM, используется sqlite3)
- **AI:** Google Gemini 2.5 Flash через OpenRouter (OpenAI-совместимый API)
- **Отправка email:** aiosmtplib + SMTP (Яндекс 360 / MailHog для разработки)
- **Rate limiting:** slowapi (in-memory storage)
- **Логирование:** TimedRotatingFileHandler (ежедневная ротация, хранение 7 дней)
- **Контейнеризация:** Docker, Docker Compose
- **Фронтенд:** Tailwind CSS, Vanilla JS, статические файлы

## 🚀 Запуск проекта

### Локально

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # отредактируйте .env, вставив свои ключи
uvicorn app.main:app --reload
```

Откройте http://localhost:8000 — лендинг, http://localhost:8000/dashboard — дашборд, http://localhost:8000/docs — Swagger.

### Docker Compose (рекомендуется)

```bash
docker-compose up --build
```

Сервисы:

- `app` — FastAPI на порту 8000
- `mailhog` — SMTP-эмулятор (письма доступны на http://localhost:8025)

## ⚙️ Переменные окружения (.env)

| Переменная     | Назначение                         |
| -------------- | ---------------------------------- |
| SMTP_HOST      | Адрес SMTP-сервера                 |
| SMTP_PORT      | Порт (465 для Яндекс)              |
| SMTP_USER      | Логин                              |
| SMTP_PASSWORD  | Пароль (или пароль приложения)     |
| SMTP_FROM      | Отправитель писем                  |
| OWNER_EMAIL    | Email для уведомлений владельцу    |
| OPENAI_API_KEY | API-ключ OpenRouter (sk-or-v1-...) |
| AI_MODEL       | Модель (google/gemini-2.5-flash)   |
| RATE_LIMIT     | Лимит запросов (5/hour)            |

## 🧱 Архитектура

Проект построен по слоистой схеме:

```
app/
  routers/          # обработчики HTTP-запросов (аналог контроллеров)
  services/         # бизнес-логика (contact_service, ai_service, email_service)
  models/           # Pydantic-схемы для валидации
  utils/            # rate limiter, exceptions
  middleware/       # logging middleware
static/             # статика (лендинг + дашборд)
data/               # SQLite база и файлы состояния
logs/               # логи с ротацией
```

**Поток обработки запроса:**  
`Request → CORS → Logging Middleware → Rate Limiter → Router → Service → DB/AI/Email → Response`

## 📡 API Эндпоинты

### `POST /api/contact` – отправить обращение

**Тело запроса (JSON):**

```json
{
  "name": "Иван",
  "phone": "+79001234567",
  "email": "ivan@example.com",
  "comment": "Здравствуйте, хочу заказать сайт"
}
```

**Валидация:**

- name – мин. 2 символа
- phone – формат +7xxxxxxxxxx, мин. 6 цифр
- email – корректный адрес
- comment – от 10 до 1000 символов

**Успешный ответ (201):**

```json
{
  "message": "Спасибо за обращение! Мы свяжемся с вами.",
  "contact_id": 1
}
```

**Ошибки:**

- `422` – невалидные данные (перечисление полей)
- `429` – превышен лимит запросов (5 в час с одного IP)
- `500` – внутренняя ошибка сервера

**Бизнес-логика:**  
После валидации данные сохраняются в SQLite → вызывается AI для анализа тональности и генерации ответа → обновляется запись в БД → отправляются два письма: уведомление владельцу и ответ пользователю.

### `GET /api/health` – проверка статуса

```json
{ "status": "ok", "version": "1.0.0" }
```

### `GET /api/metrics` – статистика обращений

```json
{
  "total_contacts": 15,
  "today_contacts": 3,
  "sentiment_distribution": {
    "neutral": 10,
    "positive": 4,
    "negative": 1
  }
}
```

### `GET /api/contacts?limit=10` – последние обращения

Возвращает массив контактов с полями id, name, email, comment, sentiment, reply, created_at.

## 🤖 AI-интеграция

**Провайдер:** Google Gemini (через OpenRouter для обхода региональных ограничений).  
**Реализованные функции:**

- **Анализ тональности** – определяет настроение комментария (positive/negative/neutral)
- **Генерация ответа** – вежливый персонализированный ответ на русском языке

**Промпты:**

- _Sentiment:_ «Определи тональность комментария пользователя. Ответь ровно одним словом: positive, negative или neutral. Комментарий: {text} Тональность:»
- _Reply:_ «Ты вежливый представитель службы поддержки разработчика. Пользователь {name} оставил комментарий: "{text}". Сгенерируй персонализированный ответ на русском языке, подтверждающий получение обращения и обещающий рассмотреть вопрос. Ответ должен быть коротким, до 100 слов.»

**Graceful fallback:**  
Если API-ключ не задан или сервис недоступен (исключение при вызове), тональность принудительно устанавливается в "neutral", а ответ генерируется по шаблону. Сервис продолжает работать без деградации основного функционала.

## 📊 Дашборд

Страница `/dashboard` содержит:

- текущие метрики обращений
- таблицу последних запросов с AI-результатами
- кнопки для ручного тестирования каждого эндпоинта
- автоматические тесты API (запускаются одной кнопкой, проверяют health, валидацию, metrics, contacts)

## 🧪 Тестирование

В папке `app/tests.py` находятся автоматические тесты, проверяющие:

- Health Check
- Валидацию (422)
- Эндпоинт метрик
- Эндпоинт контактов

Запустить тесты можно через дашборд (кнопка «Прогнать все тесты») или напрямую GET `/api/run-tests`.

Коллекция для Postman: `DevLanding_API.postman_collection.json` в корне репозитория.

## 💾 Хранение данных

- **Контакты:** SQLite (`data/app.db`), таблица `contacts`
- **Логи:** `logs/app.log`, ежедневная ротация, 7 дней хранения
- **Rate limiting:** in-memory через slowapi (сбрасывается при перезапуске)
- **Статистика:** агрегируется из таблицы contacts

## 🚀 Деплой
Проект развёрнут в Яндекс Cloud (Serverless Containers) и доступен по адресу:  
[https://bbadue51mlbke378lu87.containers.yandexcloud.net](https://bbadue51mlbke378lu87.containers.yandexcloud.net)

## 🤝 Использование AI в разработке

- Часть кода (структура AI-сервиса, промпты, отдельные функции) написана с помощью AI-ассистента в процессе диалога.
- Ручные правки: интеграция OpenRouter, отладка rate limiting, верстка дашборда, настройка логирования, обработка ошибок, написание тестов.
