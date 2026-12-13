from src.model.entities_model import TicketSystemModel, DatabaseOperationError
from src.view.console_view import ConsoleView


class AppController:
    def __init__(self, model: TicketSystemModel, view: ConsoleView):
        self.model = model
        self.view = view

    def run(self):
        while True:
            choice = self.view.show_main_menu()
            try:
                if choice == "0":
                    print("Роботу застосунку завершено.")
                    break
                elif choice == "1":
                    self._handle_read()
                elif choice == "2":
                    self._handle_create()
                elif choice == "3":
                    self._handle_update()
                elif choice == "4":
                    self._handle_delete()
                elif choice == "5":
                    self._handle_generate()
                elif choice == "6":
                    self._handle_search_1()
                elif choice == "7":
                    self._handle_search_2()
                elif choice == "8":
                    self._handle_search_3()
                else:
                    self.view.show_error("Невірний пункт меню. Оберіть цифру від 0 до 8.")
            except DatabaseOperationError as db_err:
                self.view.show_error(str(db_err))
            except ValueError as val_err:
                self.view.show_error(f"Некоректне введення користувача: {val_err}")

    def _handle_read(self):
        table = self.view.choose_table()
        if not table:
            self.view.show_error("Таблицю не обрано.")
            return
        limit = int(self.view.prompt("Скільки останніх записів показати (напр. 15): "))
        rows = self.model.fetch_rows(table, limit=limit)
        self.view.show_table(rows)

    def _handle_create(self):
        table = self.view.choose_table()
        if table == "venues":
            name = self.view.prompt("Назва локації: ")
            address = self.view.prompt("Адреса: ")
            capacity = int(self.view.prompt("Місткість (> 0): "))
            row = self.model.insert_venue(name, address, capacity)
            self.view.show_success(f"Додано локацію з venue_id = {row['venue_id']}")
        elif table == "customers":
            full_name = self.view.prompt("ПІБ глядача: ")
            email = self.view.prompt("Email: ")
            phone = self.view.prompt("Телефон: ")
            is_vip = self.view.prompt_bool("VIP-статус")
            row = self.model.insert_customer(full_name, email, phone, is_vip)
            self.view.show_success(f"Додано глядача з customer_id = {row['customer_id']}")
        elif table == "events":
            title = self.view.prompt("Назва заходу: ")
            event_date = self.view.prompt("Дата проведення (РРРР-ММ-ДД): ")
            ticket_price = int(self.view.prompt("Ціна квитка (>= 0): "))
            venue_id = int(self.view.prompt("ID локації (venue_id): "))
            row = self.model.insert_event(title, event_date, ticket_price, venue_id)
            self.view.show_success(f"Додано захід з event_id = {row['event_id']}")
        elif table == "ticket_purchases":
            event_id = int(self.view.prompt("ID заходу (event_id): "))
            customer_id = int(self.view.prompt("ID глядача (customer_id): "))
            tickets_count = int(self.view.prompt("Кількість квитків (> 0): "))
            is_paid = self.view.prompt_bool("Оплачено")
            row = self.model.insert_purchase(event_id, customer_id, tickets_count, is_paid)
            self.view.show_success(
                f"Оформлено покупку (event_id={row['event_id']}, customer_id={row['customer_id']})"
            )
        else:
            self.view.show_error("Невідома таблиця.")

    def _handle_update(self):
        table = self.view.choose_table()
        if table == "venues":
            vid = int(self.view.prompt("ID локації (venue_id): "))
            addr = self.view.prompt("Нова адреса: ")
            cap = int(self.view.prompt("Нова місткість: "))
            ok = self.model.update_venue(vid, addr, cap)
        elif table == "customers":
            cid = int(self.view.prompt("ID глядача (customer_id): "))
            phone = self.view.prompt("Новий телефон: ")
            vip = self.view.prompt_bool("VIP-статус")
            ok = self.model.update_customer(cid, phone, vip)
        elif table == "events":
            eid = int(self.view.prompt("ID заходу (event_id): "))
            edate = self.view.prompt("Нова дата (РРРР-ММ-ДД): ")
            price = int(self.view.prompt("Нова ціна квитка: "))
            ok = self.model.update_event(eid, edate, price)
        elif table == "ticket_purchases":
            eid = int(self.view.prompt("ID заходу (event_id): "))
            cid = int(self.view.prompt("ID глядача (customer_id): "))
            cnt = int(self.view.prompt("Нова кількість квитків: "))
            paid = self.view.prompt_bool("Оплачено")
            ok = self.model.update_purchase(eid, cid, cnt, paid)
        else:
            self.view.show_error("Невідома таблиця.")
            return
        if ok:
            self.view.show_success("Запис успішно оновлено.")
        else:
            self.view.show_error("Запис із вказаним первинним ключем не знайдено.")

    def _handle_delete(self):
        table = self.view.choose_table()
        if not table:
            self.view.show_error("Таблицю не обрано.")
            return
        if table == "ticket_purchases":
            eid = int(self.view.prompt("Введіть event_id для видалення покупки: "))
            cid = int(self.view.prompt("Введіть customer_id для видалення покупки: "))
            ok = self.model.delete_purchase(eid, cid)
        else:
            rec_id = int(self.view.prompt(f"Введіть ID запису для видалення з {table}: "))
            ok = self.model.delete_single_pk(table, rec_id)
        if ok:
            self.view.show_success(f"Запис успішно видалено з таблиці {table}.")
        else:
            self.view.show_error("Запис із вказаним ключем не знайдено.")

    def _handle_generate(self):
        v_cnt = int(self.view.prompt("Кількість локацій (venues, напр. 100): "))
        c_cnt = int(self.view.prompt("Кількість глядачів (customers, напр. 2000): "))
        e_cnt = int(self.view.prompt("Кількість заходів (events, напр. 500): "))
        p_cnt = int(self.view.prompt("Кількість покупок квитків (ticket_purchases, напр. 100000): "))
        if min(v_cnt, c_cnt, e_cnt, p_cnt) < 0:
            raise ValueError("Кількість записів не може бути від'ємною.")
        inserted, ms = self.model.generate_bulk_data(v_cnt, c_cnt, e_cnt, p_cnt)
        self.view.show_success(
            f"Згенеровано записів: venues={inserted['venues']}, customers={inserted['customers']}, "
            f"events={inserted['events']}, ticket_purchases={inserted['ticket_purchases']} за {ms:.2f} мс."
        )

    def _handle_search_1(self):
        addr = self.view.prompt("Шаблон адреси локації (LIKE, напр. вул.): ")
        p_min = int(self.view.prompt("Мінімальна ціна квитка: "))
        p_max = int(self.view.prompt("Максимальна ціна квитка: "))
        d_from = self.view.prompt("Дата заходу від (РРРР-ММ-ДД): ")
        d_to = self.view.prompt("Дата заходу до (РРРР-ММ-ДД): ")
        rows, ms = self.model.search_events_by_venue_and_range(addr, p_min, p_max, d_from, d_to)
        self.view.show_table(rows, ms)

    def _handle_search_2(self):
        name = self.view.prompt("Шаблон ПІБ глядача (LIKE, напр. Шевченко): ")
        vip = self.view.prompt_bool("Тільки VIP-глядачі (is_vip)")
        paid = self.view.prompt_bool("Тільки оплачені квитки (is_paid)")
        t_min = int(self.view.prompt("Мінімальна кількість квитків: "))
        t_max = int(self.view.prompt("Максимальна кількість квитків: "))
        rows, ms = self.model.search_customer_purchases(name, vip, paid, t_min, t_max)
        self.view.show_table(rows, ms)

    def _handle_search_3(self):
        paid = self.view.prompt_bool("Враховувати лише оплачені покупки (is_paid)")
        d_from = self.view.prompt("Дата проведення заходу від (РРРР-ММ-ДД): ")
        d_to = self.view.prompt("Дата проведення заходу до (РРРР-ММ-ДД): ")
        min_sold = int(self.view.prompt("Мінімальна кількість проданих квитків (HAVING): "))
        rows, ms = self.model.search_venue_sales_analytics(paid, d_from, d_to, min_sold)
        self.view.show_table(rows, ms)
