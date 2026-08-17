# ДЗ Тема: Основи веб-технологій

Простий веб-застосунок на стандартній бібліотеці Python (`http.server`) з маршрутизацією,
обробкою форми та Jinja2-шаблоном.

## Маршрути

| Маршрут          | Метод | Опис                                                     |
| ---------------- | ----- | -------------------------------------------------------- |
| `/`              | GET   | `templates/index.html`                                    |
| `/message`       | GET   | `templates/message.html` — форма                          |
| `/message`       | POST  | зберігає повідомлення та редіректить на `/read`           |
| `/read`          | GET   | Jinja2-сторінка з усіма повідомленнями з `data.json`      |
| `/static/*`      | GET   | статика: `style.css`, `logo.png`                          |
| будь-що інше     | —     | `templates/error.html` зі статусом `404 Not Found`        |

Повідомлення дописуються у `storage/data.json`, де ключ — час отримання `datetime.now()`:

```json
{
  "2022-10-29 20:20:58.020261": {
    "username": "krabaton",
    "message": "First message"
  }
}
```

## Локальний запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Застосунок буде доступний за адресою http://localhost:3000

## Запуск у Docker

```bash
docker compose up --build
```

Каталог `storage/` змонтований як volume (`./storage:/app/storage`), тому `data.json`
зберігається на хості й переживає перезапуск та видалення контейнера.

Зупинити:

```bash
docker compose down
```

Без compose:

```bash
docker build -t hw03 .
docker run -p 3000:3000 -v "$(pwd)/storage:/app/storage" hw03
```
