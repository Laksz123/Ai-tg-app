# AI Assistant Telegram Bot

Универсальный Telegram-бот для работы с множеством AI-моделей для генерации текста, изображений, видео и аудио.

## Возможности

### AI Модели

**Текстовые модели:**
- GPT-4o, GPT-4o Mini
- Claude 3.5 Sonnet, Claude 3.5 Haiku
- Gemini 2.0 Flash
- DeepSeek Chat

**Изображения:**
- FLUX Pro
- DALL-E 3
- Midjourney (в разработке)

**Видео:**
- Veo 3 (в разработке)
- Kling 1.5 (в разработке)
- Hailuo 02 (в разработке)
- Pika 1.5 (в разработке)

**Аудио:**
- Suno v3.5 (в разработке)

### Функционал

- Система подписок (Free, Basic, Advanced)
- Квотирование запросов
- История запросов
- Статистика использования
- Административная панель
- База данных на Supabase
- Автоматическое резервное копирование

## Установка

### 1. Клонирование репозитория

```bash
git clone <repository_url>
cd project
```

### 2. Настройка окружения

Отредактируйте файл `.env`:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather

SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key

OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
GOOGLE_API_KEY=your_google_key
DEEPSEEK_API_KEY=your_deepseek_key

FLUX_API_KEY=your_flux_key

ADMIN_USER_IDS=123456789,987654321
```

### 3. Получение Telegram Bot Token

1. Найдите [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям
4. Скопируйте полученный токен в `.env`

### 4. База данных

База данных Supabase уже настроена и готова к использованию. Миграции применены автоматически.

### 5. Запуск

#### Локальный запуск

```bash
pip install -r requirements.txt
python bot/main.py
```

#### Docker

```bash
docker-compose up -d
```

Просмотр логов:
```bash
docker-compose logs -f
```

Остановка:
```bash
docker-compose down
```

## Структура проекта

```
project/
├── bot/
│   ├── main.py                 # Точка входа
│   ├── config.py               # Конфигурация
│   ├── keyboards.py            # Клавиатуры бота
│   ├── handlers/               # Обработчики команд
│   │   ├── start.py
│   │   ├── models.py
│   │   ├── profile.py
│   │   ├── subscription.py
│   │   └── admin.py
│   ├── ai_models/              # AI модели
│   │   ├── base_model.py
│   │   ├── text_models.py
│   │   ├── image_models.py
│   │   ├── video_models.py
│   │   ├── audio_models.py
│   │   └── model_registry.py
│   └── database/               # База данных
│       └── supabase_client.py
├── .env                        # Переменные окружения
├── requirements.txt            # Python зависимости
├── Dockerfile                  # Docker образ
├── docker-compose.yml          # Docker Compose конфигурация
└── backup_db.py               # Скрипт резервного копирования
```

## Использование

### Команды бота

- `/start` - Начать работу с ботом
- `/help` - Справка по использованию
- `/profile` - Просмотр профиля и статистики
- `/admin` - Панель администратора (только для админов)

### Административные команды

- `/stats` - Общая статистика бота
- `/grant_subscription` - Выдать подписку пользователю
- `/user_info <user_id>` - Информация о пользователе

### Тарифные планы

**FREE (по умолчанию):**
- 10 текстовых запросов/день
- 3 изображения/день
- Доступ к базовым моделям

**BASIC (990₽/месяц):**
- 1000 текстовых запросов
- 100 изображений
- 20 видео
- 50 аудио

**ADVANCED (2990₽/месяц):**
- 5000 текстовых запросов
- 500 изображений
- 100 видео
- 200 аудио

## Резервное копирование

Запуск резервного копирования вручную:

```bash
python backup_db.py
```

Для автоматического резервного копирования добавьте в crontab:

```bash
# Ежедневный бэкап в 3:00
0 3 * * * /usr/bin/python /path/to/project/backup_db.py
```

## Деплой на RUVDS

### 1. Подключение к серверу

```bash
ssh root@your_server_ip
```

### 2. Установка Docker

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

### 3. Клонирование проекта

```bash
git clone <repository_url>
cd project
```

### 4. Настройка .env

```bash
nano .env
# Заполните все необходимые переменные
```

### 5. Запуск

```bash
docker-compose up -d
```

### 6. Мониторинг

```bash
docker-compose logs -f bot
```

## Безопасность

- Все API ключи хранятся в `.env` и не коммитятся в репозиторий
- Используется Row Level Security (RLS) в Supabase
- Административные команды доступны только указанным пользователям
- Регулярное резервное копирование данных

## Разработка

### Добавление новой AI модели

1. Создайте класс модели в соответствующем файле (`text_models.py`, `image_models.py`, и т.д.)
2. Наследуйтесь от `AIModel`
3. Реализуйте метод `generate()`
4. Добавьте модель в `model_registry.py`
5. Добавьте API ключ в `.env` и `config.py`

### Добавление новой команды

1. Создайте обработчик в `handlers/`
2. Зарегистрируйте роутер в `main.py`
3. Добавьте клавиатуру в `keyboards.py` при необходимости

## Поддержка

Для получения помощи:
1. Проверьте логи: `docker-compose logs -f`
2. Убедитесь, что все API ключи корректны
3. Проверьте подключение к Supabase

## Лицензия

Proprietary - Все права защищены
