-- Запит 1: Пошук заходів за шаблоном назви/адреси локації (ILIKE), діапазоном цін (BETWEEN) та діапазоном дат (BETWEEN)
SELECT
    e.event_id,
    e.title,
    e.event_date,
    e.ticket_price,
    v.name AS venue_name,
    v.address,
    v.capacity
FROM public.events e
JOIN public.venues v ON e.venue_id = v.venue_id
WHERE v.address ILIKE %s
  AND e.ticket_price BETWEEN %s AND %s
  AND e.event_date BETWEEN %s AND %s
ORDER BY e.event_date ASC
LIMIT 50;

-- Запит 2: Пошук покупок квитків (3 таблиці: ticket_purchases + customers + events)
-- Умови: шаблон ПІБ клієнта (ILIKE), VIP-статус (BOOLEAN), статус оплати (BOOLEAN) та діапазон кількості квитків (BETWEEN)
SELECT
    tp.event_id,
    tp.customer_id,
    c.full_name,
    c.email,
    c.is_vip,
    e.title AS event_title,
    e.ticket_price,
    tp.tickets_count,
    (e.ticket_price * tp.tickets_count) AS total_cost,
    tp.is_paid
FROM public.ticket_purchases tp
JOIN public.customers c ON tp.customer_id = c.customer_id
JOIN public.events e ON tp.event_id = e.event_id
WHERE c.full_name ILIKE %s
  AND c.is_vip = %s
  AND tp.is_paid = %s
  AND tp.tickets_count BETWEEN %s AND %s
ORDER BY total_cost DESC
LIMIT 50;

-- Запит 3: Агрегована статистика продажів квитків по локаціях та заходах (JOIN 3 таблиць + GROUP BY + HAVING)
SELECT
    v.name AS venue_name,
    e.title AS event_title,
    e.event_date,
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
