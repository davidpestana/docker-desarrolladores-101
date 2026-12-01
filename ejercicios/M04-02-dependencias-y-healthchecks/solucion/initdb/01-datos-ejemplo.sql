-- Se ejecuta solo la primera vez que arranca PostgreSQL con el directorio de datos vacío.
CREATE TABLE mensajes (id serial PRIMARY KEY, texto text NOT NULL);
INSERT INTO mensajes (texto) VALUES
  ('Primer mensaje de ejemplo'),
  ('Segundo mensaje de ejemplo'),
  ('Tercer mensaje de ejemplo');

-- Simula una carga de datos grande: la inicialización tarda 10 segundos más
SELECT pg_sleep(10);
