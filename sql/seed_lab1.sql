-- Початкові тестові дані з Лабораторної роботи №1
INSERT INTO public.venues (name, address, capacity) VALUES
    ('Національна опера України', 'вул. Володимирська, 50', 1300),
    ('Палац Україна', 'вул. Велика Васильківська, 103', 3700),
    ('Театр ім. Івана Франка', 'пл. Івана Франка, 3', 750)
ON CONFLICT (name) DO NOTHING;

INSERT INTO public.customers (full_name, email, phone, is_vip) VALUES
    ('Шевченко Андрій Миколайович', 'shevchenko@gmail.com', '+380501112233', TRUE),
    ('Ковальчук Марія Олександрівна', 'kovalchuk@ukr.net', '+380672223344', FALSE),
    ('Ткаченко Дмитро Васильович', 'tkachenko@kpi.ua', '+380933334455', TRUE)
ON CONFLICT (email) DO NOTHING;

INSERT INTO public.events (title, event_date, ticket_price, venue_id) VALUES
    ('Вистава Конотопська відьма', '2026-10-15', 800, 3),
    ('Вечір симфонічної музики', '2026-10-22', 650, 1),
    ('Благодійний рок-концерт', '2026-11-05', 1200, 2)
ON CONFLICT (title) DO NOTHING;

INSERT INTO public.ticket_purchases (event_id, customer_id, tickets_count, is_paid) VALUES
    (1, 1, 2, TRUE),
    (1, 2, 4, TRUE),
    (2, 3, 1, FALSE),
    (3, 1, 3, TRUE)
ON CONFLICT (event_id, customer_id) DO NOTHING;
