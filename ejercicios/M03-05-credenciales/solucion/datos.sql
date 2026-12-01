-- Datos de ejemplo: una lista de tareas con tres filas
CREATE TABLE tareas (
    id     serial PRIMARY KEY,
    titulo text    NOT NULL,
    hecha  boolean NOT NULL DEFAULT false
);

INSERT INTO tareas (titulo, hecha) VALUES
    ('Instalar Docker', true),
    ('Crear un volumen', false),
    ('Recrear el contenedor', false);
