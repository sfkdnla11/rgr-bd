-- Схема бази даних «Продаж квитків на культурні заходи» (на основі Лабораторної роботи №1)
DROP TABLE IF EXISTS public.ticket_purchases CASCADE;
DROP TABLE IF EXISTS public.events CASCADE;
DROP TABLE IF EXISTS public.customers CASCADE;
DROP TABLE IF EXISTS public.venues CASCADE;

CREATE TABLE public.venues (
    venue_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(150) NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0),
    CONSTRAINT uq_venues_name UNIQUE (name)
);

CREATE TABLE public.customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    is_vip BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT uq_customers_email UNIQUE (email)
);

CREATE TABLE public.events (
    event_id SERIAL PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    event_date DATE NOT NULL,
    ticket_price INTEGER NOT NULL CHECK (ticket_price >= 0),
    venue_id INTEGER NOT NULL,
    CONSTRAINT uq_events_title UNIQUE (title),
    CONSTRAINT fk_events_venue FOREIGN KEY (venue_id)
        REFERENCES public.venues (venue_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE public.ticket_purchases (
    event_id INTEGER NOT NULL,
    customer_id INTEGER NOT NULL,
    tickets_count INTEGER NOT NULL CHECK (tickets_count > 0),
    is_paid BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT pk_ticket_purchases PRIMARY KEY (event_id, customer_id),
    CONSTRAINT fk_purchases_event FOREIGN KEY (event_id)
        REFERENCES public.events (event_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_purchases_customer FOREIGN KEY (customer_id)
        REFERENCES public.customers (customer_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE INDEX idx_events_venue_id ON public.events (venue_id);
CREATE INDEX idx_events_date ON public.events (event_date);
CREATE INDEX idx_purchases_customer_id ON public.ticket_purchases (customer_id);
