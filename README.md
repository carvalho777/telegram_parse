# Telegram Group Message Parser

Парсер для получения информации об авторах сообщений из Telegram групп и каналов.

## Описание

Скрипт подключается к Telegram, сканирует сообщения в указанных группах/каналах и сохраняет информацию об авторах в формат CSV и XLSX с подсчётом количества сообщений каждого пользователя.

## Требования

- Python 3.8+
- Telegram API credentials (API ID и API Hash)

## Установка

1. Клонируйте репозиторий и перейдите в папку:
```bash
git clone https://github.com/YOUR_USERNAME/telegram-parser.git
cd telegram-parser
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` на основе `.env.example`:
```bash
cp .env.example .env
```

4. Заполните `.env` с вашими Telegram API credentials:
   - Получить API ID и API HASH можно на https://my.telegram.org/apps
   - Укажите номер телефона вашего аккаунта Telegram

## Использование

### Базовое использование

```bash
python parse.py
```

### С параметрами

```bash
python parse.py --api-id 123456 --api-hash abc123def456 --phone +79991234567
```

### Параметры

- `--api-id` : Telegram API ID (или из переменной окружения TELEGRAM_API_ID)
- `--api-hash` : Telegram API Hash (или из переменной окружения TELEGRAM_API_HASH)
- `--phone` : Номер телефона Telegram (или из переменной окружения TELEGRAM_PHONE)
- `--session` : Имя файла сессии (по умолчанию "session")
- `--limit` : Количество последних сообщений для сканирования (по умолчанию все)
- `--out-dir` : Директория для сохранения CSV файлов (по умолчанию текущая папка)

### Примеры

Парсить последние 10000 сообщений и сохранить в папку `results`:

```bash
python parse.py --limit 10000 --out-dir results
```

## Выходные данные

Скрипт создаёт два файла для каждой группы:
- `{group_name}_participants.csv` - CSV формат
- `{group_name}_participants.xlsx` - Excel формат

Со следующими колонками:
- `user_id` - ID пользователя в Telegram
- `access_hash` - Access hash пользователя
- `username` - Username (если установлен)
- `first_name` - Имя
- `last_name` - Фамилия
- `is_bot` - Является ли пользователь ботом
- `message_count` - Количество сообщений от этого пользователя

## Примечания

- При первом запуске потребуется авторизация в Telegram
- Сессия сохраняется в файл `session.session`
- Для повторного запуска авторизация не требуется

## Лицензия

MIT
