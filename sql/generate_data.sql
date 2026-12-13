-- Пакетна генерація псевдовипадкових тестових даних засобами SQL у PostgreSQL

-- 1. Генерація локацій (venues)
INSERT INTO public.venues (name, address, capacity)
SELECT
    (ARRAY['Палац культури', 'Концерт-хол', 'Арт-простір', 'Філармонія', 'Драматичний театр', 'Арена'])[1 + (random() * 5)::int]
    || ' №' || g || '_' || substr(md5(random()::text), 1, 5),
    'вул. Центральна, ' || (1 + (random() * 180)::int),
    200 + (random() * 4800)::int
FROM generate_series(1, 100) AS g
ON CONFLICT (name) DO NOTHING;

-- 2. Генерація глядачів (customers)
INSERT INTO public.customers (full_name, email, phone, is_vip)
SELECT
    (ARRAY['Шевченко', 'Ковальчук', 'Ткаченко', 'Бондаренко', 'Мельник', 'Кравчук', 'Савченко', 'Олійник'])[1 + (random() * 7)::int] || ' ' ||
    (ARRAY['Андрій', 'Марія', 'Дмитро', 'Софія', 'Олена', 'Максим', 'Ірина', 'Тарас'])[1 + (random() * 7)::int] || ' ' ||
    (ARRAY['Миколайович', 'Олександрівна', 'Васильович', 'Ігорівна', 'Сергійович'])[1 + (random() * 4)::int],
    'user_' || g || '_' || chr(97 + (random() * 25)::int) || chr(97 + (random() * 25)::int) || '@' ||
    (ARRAY['gmail.com', 'ukr.net', 'kpi.ua', 'outlook.com'])[1 + (random() * 3)::int],
    '+380' || LPAD((500000000 + g)::text, 9, '0'),
    (random() > 0.75)
FROM generate_series(1, 2000) AS g
ON CONFLICT (email) DO NOTHING;

-- 3. Генерація заходів (events) із посиланням на реальні venue_id
WITH v_ids AS (
    SELECT array_agg(venue_id) AS ids FROM public.venues
)
INSERT INTO public.events (title, event_date, ticket_price, venue_id)
SELECT
    (ARRAY['Вистава', 'Концерт', 'Фестиваль', 'Симфонічний вечір', 'Балет', 'Стендап-шоу'])[1 + (random() * 5)::int]
    || ' «Подія #' || g || '_' || substr(md5(random()::text), 1, 4) || '»',
    DATE '2026-01-01' + ((random() * 364)::int),
    200 + (random() * 2300)::int,
    v_ids.ids[1 + (random() * (array_length(v_ids.ids, 1) - 1))::int]
FROM generate_series(1, 500) AS g, v_ids
ON CONFLICT (title) DO NOTHING;

-- 4. Генерація 100 000 записів в асоціативній таблиці ticket_purchases
-- Складений первинний ключ (event_id, customer_id) формується декартовим відображенням індексу g
WITH e_ids AS (SELECT array_agg(event_id ORDER BY event_id) AS ids FROM public.events),
     c_ids AS (SELECT array_agg(customer_id ORDER BY customer_id) AS ids FROM public.customers)
INSERT INTO public.ticket_purchases (event_id, customer_id, tickets_count, is_paid)
SELECT
    e_ids.ids[1 + ((g - 1) % array_length(e_ids.ids, 1))],
    c_ids.ids[1 + (((g - 1) / array_length(e_ids.ids, 1)) % array_length(c_ids.ids, 1))],
    1 + (random() * 5)::int,
    (random() > 0.2)
FROM generate_series(1, 100000) AS g, e_ids, c_ids
ON CONFLICT (event_id, customer_id) DO NOTHING;
