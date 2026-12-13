# РГР: Застосунок бази даних «Продаж квитків на культурні заходи» (PostgreSQL + Psycopg 3)

## 1. Мета роботи та предметна область
Метою розрахунково-графічної роботи є розроблення консольного прикладного застосунку мовою Python 3 для взаємодії з реляційною СУБД **PostgreSQL** засобами параметризованих SQL-запитів (`psycopg` 3) із дотриманням архітектурного шаблону **Model–View–Controller (MVC)**.

Предметна область та структура бази даних базуються на **Лабораторній роботі № 1** ([репозиторій Lab1bd](https://github.com/sfkdnla11/Lab1bd)) — **«Продаж квитків на культурні заходи»**:
- `public.venues` (Локації) — `venue_id` (PK), `name` (UNIQUE), `address`, `capacity` (`CHECK > 0`);
- `public.customers` (Глядачі) — `customer_id` (PK), `full_name`, `email` (UNIQUE), `phone`, `is_vip` (BOOLEAN);
- `public.events` (Культурні заходи) — `event_id` (PK), `title` (UNIQUE), `event_date` (DATE), `ticket_price` (`CHECK >= 0`), `venue_id` (FK `fk_events_venue` &rarr; `venues`, `ON DELETE RESTRICT`);
- `public.ticket_purchases` (Покупки квитків, розв'язання зв'язку N:M) — складений первинний ключ `(event_id, customer_id)`, `event_id` (FK `fk_purchases_event` &rarr; `events`, `ON DELETE CASCADE`), `customer_id` (FK `fk_purchases_customer` &rarr; `customers`, `ON DELETE RESTRICT`), `tickets_count` (`CHECK > 0`), `is_paid` (BOOLEAN).

## 2. Структура проєкту (MVC)
```text
rgr_postgres_tickets/
├── sql/
│   ├── schema.sql           # DDL-скрипт створення таблиць та обмежень цілісності (Лаб. №1)
│   ├── seed_lab1.sql        # Початкові тестові записи з Лабораторної роботи №1
│   ├── generate_data.sql    # SQL-скрипт пакетної генерації тестових даних (100 000+ записів)
│   └── search_queries.sql   # Три багатотабличні параметризовані пошукові запити
├── src/
│   ├── config.py            # Завантаження параметрів підключення з .env
│   ├── model/
│   │   ├── database.py      # Підключення до PostgreSQL (Psycopg 3)
│   │   └── entities_model.py# CRUD-операції, SQL-генерація, пошук та переклад помилок PostgreSQL
│   ├── view/
│   │   └── console_view.py  # Консольний інтерфейс користувача, вивід таблиць (tabulate)
│   └── controller/
│       └── app_controller.py# Обробка сценаріїв меню, координація Model та View
├── main.py                  # Точка входу в застосунок
├── requirements.txt         # Залежності Python
├── .env.example             # Приклад конфігурації (без секретних даних)
└── README.md                # Документація проєкту
```

## 3. Залежності та налаштування запуску
1. **Встановлення залежностей:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Створення бази даних та таблиць у PostgreSQL:**
   ```bash
   createdb -U postgres tickets_db
   psql -U postgres -d tickets_db -f sql/schema.sql
   psql -U postgres -d tickets_db -f sql/seed_lab1.sql
   ```
3. **Налаштування підключення:**
   ```bash
   cp .env.example .env
   # Вкажіть пароль до PostgreSQL у DB_PASSWORD
   ```
4. **Запуск програми:**
   ```bash
   python3 main.py
   ```

## 4. Меню користувача
- `1` — перегляд останніх записів таблиці (`READ`);
- `2` — додавання нового запису з контролем обмежень цілісності (`CREATE`);
- `3` — редагування запису за первинним ключем (`UPDATE`);
- `4` — видалення запису з перевіркою `ON DELETE RESTRICT` та `ON DELETE CASCADE` (`DELETE`);
- `5` — пакетна генерація псевдовипадкових даних у PostgreSQL (`generate_series`, `random`);
- `6–8` — три параметризовані багатотабличні пошукові запити з вимірюванням часу виконання у мілісекундах.
