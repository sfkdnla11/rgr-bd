import time
import psycopg
from psycopg import errors as pg_errors
from src.model.database import DatabaseConnection


class DatabaseOperationError(Exception):
    """Людинозрозуміла помилка операції з базою даних (без системного стектрейсу)."""


class TicketSystemModel:
    ALLOWED_TABLES = ("venues", "customers", "events", "ticket_purchases")

    def __init__(self, db: DatabaseConnection):
        self.db = db

    @staticmethod
    def _translate_pg_error(err: psycopg.Error) -> DatabaseOperationError:
        if isinstance(err, pg_errors.ForeignKeyViolation):
            detail = getattr(err.diag, "message_detail", "") or ""
            if "still referenced" in detail:
                return DatabaseOperationError(
                    "Помилка посилальної цілісності (RESTRICT): неможливо видалити запис, "
                    "оскільки на нього посилаються записи у залежній таблиці (events або ticket_purchases)."
                )
            return DatabaseOperationError(
                "Помилка зовнішнього ключа: вказаний venue_id, event_id або customer_id не існує у батьківській таблиці."
            )
        if isinstance(err, pg_errors.UniqueViolation):
            return DatabaseOperationError(
                "Помилка унікальності (UNIQUE / PRIMARY KEY): запис із таким унікальним значенням "
                "(назва локації, назва заходу, email клієнта або пара event_id + customer_id) вже існує."
            )
        if isinstance(err, pg_errors.CheckViolation):
            return DatabaseOperationError(
                "Помилка обмеження CHECK: числове значення має бути додатним (capacity > 0, ticket_price >= 0, tickets_count > 0)."
            )
        if isinstance(err, pg_errors.NotNullViolation):
            return DatabaseOperationError(
                "Помилка обов'язкового атрибута (NOT NULL): усі обов'язкові поля мають бути заповнені."
            )
        if isinstance(err, (pg_errors.InvalidTextRepresentation, pg_errors.DatetimeFieldOverflow)):
            return DatabaseOperationError(
                "Помилка формату введених даних: перевірте коректність цілих чисел, дати (РРРР-ММ-ДД) або логічного значення."
            )
        return DatabaseOperationError(
            "Помилка взаємодії з СУБД PostgreSQL під час виконання операції."
        )

    # ---------- READ ----------
    def fetch_rows(self, table: str, limit: int = 20) -> list[dict]:
        if table not in self.ALLOWED_TABLES:
            raise DatabaseOperationError("Невідома таблиця бази даних.")
        order_map = {
            "venues": "venue_id DESC",
            "customers": "customer_id DESC",
            "events": "event_id DESC",
            "ticket_purchases": "event_id DESC, customer_id DESC",
        }
        query = f"SELECT * FROM public.{table} ORDER BY {order_map[table]} LIMIT %s;"
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(query, (limit,))
                return cur.fetchall()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    # ---------- CREATE ----------
    def insert_venue(self, name: str, address: str, capacity: int) -> dict:
        sql = """
            INSERT INTO public.venues (name, address, capacity)
            VALUES (%s, %s, %s)
            RETURNING *;
        """
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (name, address, capacity))
                return cur.fetchone()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def insert_customer(self, full_name: str, email: str, phone: str, is_vip: bool) -> dict:
        sql = """
            INSERT INTO public.customers (full_name, email, phone, is_vip)
            VALUES (%s, %s, %s, %s)
            RETURNING *;
        """
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (full_name, email, phone, is_vip))
                return cur.fetchone()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def insert_event(self, title: str, event_date: str, ticket_price: int, venue_id: int) -> dict:
        sql = """
            INSERT INTO public.events (title, event_date, ticket_price, venue_id)
            VALUES (%s, %s, %s, %s)
            RETURNING *;
        """
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (title, event_date, ticket_price, venue_id))
                return cur.fetchone()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def insert_purchase(self, event_id: int, customer_id: int, tickets_count: int, is_paid: bool) -> dict:
        sql = """
            INSERT INTO public.ticket_purchases (event_id, customer_id, tickets_count, is_paid)
            VALUES (%s, %s, %s, %s)
            RETURNING *;
        """
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (event_id, customer_id, tickets_count, is_paid))
                return cur.fetchone()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    # ---------- UPDATE ----------
    def update_venue(self, venue_id: int, address: str, capacity: int) -> bool:
        sql = "UPDATE public.venues SET address = %s, capacity = %s WHERE venue_id = %s;"
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (address, capacity, venue_id))
                return cur.rowcount > 0
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def update_customer(self, customer_id: int, phone: str, is_vip: bool) -> bool:
        sql = "UPDATE public.customers SET phone = %s, is_vip = %s WHERE customer_id = %s;"
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (phone, is_vip, customer_id))
                return cur.rowcount > 0
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def update_event(self, event_id: int, event_date: str, ticket_price: int) -> bool:
        sql = "UPDATE public.events SET event_date = %s, ticket_price = %s WHERE event_id = %s;"
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (event_date, ticket_price, event_id))
                return cur.rowcount > 0
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def update_purchase(self, event_id: int, customer_id: int, tickets_count: int, is_paid: bool) -> bool:
        sql = """
            UPDATE public.ticket_purchases
            SET tickets_count = %s, is_paid = %s
            WHERE event_id = %s AND customer_id = %s;
        """
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (tickets_count, is_paid, event_id, customer_id))
                return cur.rowcount > 0
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    # ---------- DELETE ----------
    def delete_single_pk(self, table: str, record_id: int) -> bool:
        pk_map = {"venues": "venue_id", "customers": "customer_id", "events": "event_id"}
        if table not in pk_map:
            raise DatabaseOperationError("Невідома таблиця.")
        sql = f"DELETE FROM public.{table} WHERE {pk_map[table]} = %s;"
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (record_id,))
                return cur.rowcount > 0
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    def delete_purchase(self, event_id: int, customer_id: int) -> bool:
        sql = "DELETE FROM public.ticket_purchases WHERE event_id = %s AND customer_id = %s;"
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, (event_id, customer_id))
                return cur.rowcount > 0
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e

    # ---------- BULK RANDOM GENERATION (PURE SQL IN POSTGRESQL) ----------
    def generate_bulk_data(self, venues_cnt: int, customers_cnt: int, events_cnt: int, purchases_cnt: int) -> tuple[dict, float]:
        sql_venues = """
            INSERT INTO public.venues (name, address, capacity)
            SELECT
                (ARRAY['Палац культури', 'Концерт-хол', 'Арт-простір', 'Філармонія', 'Драматичний театр', 'Арена'])[1 + (random() * 5)::int]
                || ' №' || g || '_' || substr(md5(random()::text), 1, 5),
                'вул. Центральна, ' || (1 + (random() * 180)::int),
                200 + (random() * 4800)::int
            FROM generate_series(1, %s) AS g
            ON CONFLICT (name) DO NOTHING;
        """
        sql_customers = """
            INSERT INTO public.customers (full_name, email, phone, is_vip)
            SELECT
                (ARRAY['Шевченко', 'Ковальчук', 'Ткаченко', 'Бондаренко', 'Мельник', 'Кравчук', 'Савченко', 'Олійник'])[1 + (random() * 7)::int] || ' ' ||
                (ARRAY['Андрій', 'Марія', 'Дмитро', 'Софія', 'Олена', 'Максим', 'Ірина', 'Тарас'])[1 + (random() * 7)::int] || ' ' ||
                (ARRAY['Миколайович', 'Олександрівна', 'Васильович', 'Ігорівна', 'Сергійович'])[1 + (random() * 4)::int],
                'user_' || g || '_' || substr(md5(random()::text), 1, 6) || '@' ||
                (ARRAY['gmail.com', 'ukr.net', 'kpi.ua', 'outlook.com'])[1 + (random() * 3)::int],
                '+380' || LPAD(((100000000 + (random() * 899999999)::bigint))::text, 9, '0'),
                (random() > 0.75)
            FROM generate_series(1, %s) AS g
            ON CONFLICT (email) DO NOTHING;
        """
        sql_events = """
            WITH v_ids AS (SELECT array_agg(venue_id) AS ids FROM public.venues)
            INSERT INTO public.events (title, event_date, ticket_price, venue_id)
            SELECT
                (ARRAY['Вистава', 'Концерт', 'Фестиваль', 'Симфонічний вечір', 'Балет', 'Стендап-шоу'])[1 + (random() * 5)::int]
                || ' «Подія #' || g || '_' || substr(md5(random()::text), 1, 4) || '»',
                DATE '2026-01-01' + ((random() * 364)::int),
                200 + (random() * 2300)::int,
                v_ids.ids[1 + (random() * (array_length(v_ids.ids, 1) - 1))::int]
            FROM generate_series(1, %s) AS g, v_ids
            WHERE array_length(v_ids.ids, 1) > 0
            ON CONFLICT (title) DO NOTHING;
        """
        sql_purchases = """
            WITH e_ids AS (SELECT array_agg(event_id ORDER BY event_id) AS ids FROM public.events),
                 c_ids AS (SELECT array_agg(customer_id ORDER BY customer_id) AS ids FROM public.customers)
            INSERT INTO public.ticket_purchases (event_id, customer_id, tickets_count, is_paid)
            SELECT
                e_ids.ids[1 + ((g - 1) %% array_length(e_ids.ids, 1))],
                c_ids.ids[1 + (((g - 1) / array_length(e_ids.ids, 1)) %% array_length(c_ids.ids, 1))],
                1 + (random() * 5)::int,
                (random() > 0.2)
            FROM generate_series(1, %s) AS g, e_ids, c_ids
            WHERE array_length(e_ids.ids, 1) > 0 AND array_length(c_ids.ids, 1) > 0
            ON CONFLICT (event_id, customer_id) DO NOTHING;
        """
        t0 = time.perf_counter()
        inserted = {}
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql_venues, (venues_cnt,))
                inserted["venues"] = cur.rowcount
                cur.execute(sql_customers, (customers_cnt,))
                inserted["customers"] = cur.rowcount
                cur.execute(sql_events, (events_cnt,))
                inserted["events"] = cur.rowcount
                cur.execute(sql_purchases, (purchases_cnt,))
                inserted["ticket_purchases"] = cur.rowcount
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e
        return inserted, (time.perf_counter() - t0) * 1000.0

    # ---------- PARAMETERIZED MULTI-TABLE SEARCH QUERIES ----------
    def search_events_by_venue_and_range(
        self, address_pattern: str, min_price: int, max_price: int, date_from: str, date_to: str
    ) -> tuple[list[dict], float]:
        sql = """
            SELECT e.event_id, e.title, e.event_date, e.ticket_price,
                   v.name AS venue_name, v.address, v.capacity
            FROM public.events e
            JOIN public.venues v ON e.venue_id = v.venue_id
            WHERE v.address ILIKE %s
              AND e.ticket_price BETWEEN %s AND %s
              AND e.event_date BETWEEN %s AND %s
            ORDER BY e.event_date ASC
            LIMIT 50;
        """
        params = (f"%{address_pattern}%", min_price, max_price, date_from, date_to)
        t0 = time.perf_counter()
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e
        return rows, (time.perf_counter() - t0) * 1000.0

    def search_customer_purchases(
        self, name_pattern: str, is_vip: bool, is_paid: bool, min_tickets: int, max_tickets: int
    ) -> tuple[list[dict], float]:
        sql = """
            SELECT tp.event_id, tp.customer_id, c.full_name, c.email, c.is_vip,
                   e.title AS event_title, e.ticket_price, tp.tickets_count,
                   (e.ticket_price * tp.tickets_count) AS total_cost, tp.is_paid
            FROM public.ticket_purchases tp
            JOIN public.customers c ON tp.customer_id = c.customer_id
            JOIN public.events e ON tp.event_id = e.event_id
            WHERE c.full_name ILIKE %s
              AND c.is_vip = %s
              AND tp.is_paid = %s
              AND tp.tickets_count BETWEEN %s AND %s
            ORDER BY total_cost DESC
            LIMIT 50;
        """
        params = (f"%{name_pattern}%", is_vip, is_paid, min_tickets, max_tickets)
        t0 = time.perf_counter()
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e
        return rows, (time.perf_counter() - t0) * 1000.0

    def search_venue_sales_analytics(
        self, is_paid: bool, date_from: str, date_to: str, min_tickets_sold: int
    ) -> tuple[list[dict], float]:
        sql = """
            SELECT v.name AS venue_name, e.title AS event_title, e.event_date,
                   COUNT(tp.customer_id) AS buyers_count,
                   SUM(tp.tickets_count) AS total_tickets_sold,
                   SUM(tp.tickets_count * e.ticket_price) AS total_revenue
            FROM public.ticket_purchases tp
            JOIN public.events e ON tp.event_id = e.event_id
            JOIN public.venues v ON e.venue_id = v.venue_id
            WHERE tp.is_paid = %s
              AND e.event_date BETWEEN %s AND %s
            GROUP BY v.name, e.title, e.event_date
            HAVING SUM(tp.tickets_count) >= %s
            ORDER BY total_revenue DESC
            LIMIT 30;
        """
        params = (is_paid, date_from, date_to, min_tickets_sold)
        t0 = time.perf_counter()
        try:
            with self.db.get_connection() as conn, conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
        except psycopg.Error as e:
            raise self._translate_pg_error(e) from e
        return rows, (time.perf_counter() - t0) * 1000.0
