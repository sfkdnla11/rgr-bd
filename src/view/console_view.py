from tabulate import tabulate


class ConsoleView:
    @staticmethod
    def show_main_menu() -> str:
        print("\n" + "=" * 66)
        print("  ПРОДАЖ КВИТКІВ НА КУЛЬТУРНІ ЗАХОДИ (PostgreSQL + Psycopg 3 | MVC)")
        print("=" * 66)
        print("  1. Перегляд записів у таблицях (READ)")
        print("  2. Додавання нового запису (CREATE)")
        print("  3. Редагування існуючого запису (UPDATE)")
        print("  4. Видалення запису (DELETE — перевірка RESTRICT / CASCADE)")
        print("  5. Пакетна генерація псевдовипадкових даних (SQL)")
        print("  6. Пошук 1: Заходи за адресою локації (LIKE), ціною та датою")
        print("  7. Пошук 2: Покупки квитків (3 таблиці: LIKE + BOOLEAN + діапазон)")
        print("  8. Пошук 3: Агрегована виручка локацій (GROUP BY + HAVING)")
        print("  0. Вихід")
        print("=" * 66)
        return input("Оберіть пункт меню: ").strip()

    @staticmethod
    def choose_table() -> str:
        print("\nДоступні таблиці: [1] venues  [2] customers  [3] events  [4] ticket_purchases")
        mapping = {"1": "venues", "2": "customers", "3": "events", "4": "ticket_purchases"}
        choice = input("Оберіть таблицю (1-4): ").strip()
        return mapping.get(choice, "")

    @staticmethod
    def prompt(text: str) -> str:
        return input(text).strip()

    @staticmethod
    def prompt_bool(text: str) -> bool:
        val = input(f"{text} (true/false): ").strip().lower()
        if val in {"true", "t", "1", "yes", "y", "так"}:
            return True
        if val in {"false", "f", "0", "no", "n", "ні"}:
            return False
        raise ValueError("Очікується логічне значення True або False.")

    @staticmethod
    def show_table(rows: list[dict], elapsed_ms: float | None = None):
        if not rows:
            print("\n[Інформація] Записів за вказаними критеріями не знайдено.")
        else:
            print("\n" + tabulate(rows, headers="keys", tablefmt="psql"))
        if elapsed_ms is not None:
            print(f"[Час виконання запиту]: {elapsed_ms:.2f} мс")

    @staticmethod
    def show_success(message: str):
        print(f"\n[УСПІХ] {message}")

    @staticmethod
    def show_error(message: str):
        print(f"\n[ПОМИЛКА] {message}")
