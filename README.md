# news_digest

Веб-приложение и Telegram-бот для ежедневной сводки новостей по выбранным темам с краткими пересказами и избранным.

## Возможности

- Регистрация и вход пользователей.
- Категории новостей: technology, business, science, sports, politics.
- Краткие пересказы новостей (2-3 предложения).
- Избранное и фильтрация по категории/избранному.
- Telegram-бот с командами `/start`, `/topics`, `/digest`.
- Обновление новостей вынесено в команду `refresh_news` (удобно для cron/Task Scheduler).

## Запуск

```bash
pip install -r requirements.txt
copy .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Открыть: [http://127.0.0.1:8000](http://127.0.0.1:8000), затем зарегистрироваться.

## Обновление новостей

```bash
python manage.py refresh_news
python manage.py refresh_news --all
python manage.py refresh_news --categories technology science
```

- Без аргументов обновляются категории, которые выбраны хотя бы у одного пользователя.
- `--all` обновляет все поддерживаемые категории.

### Пример планировщика (Windows Task Scheduler)

Запуск каждый день:

`python manage.py refresh_news --all`

## Telegram-бот

```bash
set TELEGRAM_BOT_TOKEN=your_token_here
python manage.py run_bot
```

Привязка Telegram к веб-аккаунту:

1. Войдите в веб-приложение и откройте `/telegram/`.
2. Сгенерируйте код привязки.
3. Отправьте боту: `/link ВАШ_КОД`.
4. После этого сводки и темы будут общими для веба и Telegram.

## Декомпозиция по приложениям

- `apps/news` - новости, источники, пересказы, избранное.
- `apps/users` - `UserProfile` и связь с Telegram.
- `apps/bot` - Telegram-бот и management command `run_bot`.
