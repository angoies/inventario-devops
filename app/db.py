"""Acceso sencillo a PostgreSQL para la aplicación de ejemplo."""
import os


def connect():
    """Abre una conexión usando la configuración del contenedor."""
    import psycopg
    from psycopg.rows import dict_row

    return psycopg.connect(
        host=os.environ.get("DB_HOST", "db"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "inventario"),
        user=os.environ.get("DB_USER", "inventario"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,
    )


def initialize():
    """Crea y rellena la tabla si es la primera ejecución."""
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                stock INTEGER NOT NULL CHECK (stock >= 0)
            )
        """)
        conn.execute("""
            INSERT INTO productos (id, nombre, stock) VALUES
                (1, 'Teclado', 8),
                (2, 'Monitor', 4),
                (3, 'Cable de red', 15)
            ON CONFLICT (id) DO NOTHING
        """)


def ready():
    """Comprueba que se puede consultar la tabla real."""
    import psycopg

    try:
        with connect() as conn:
            conn.execute("SELECT id FROM productos LIMIT 1").fetchone()
        return True
    except psycopg.Error:
        return False


def list_products():
    """Devuelve el inventario ordenado por identificador."""
    with connect() as conn:
        return conn.execute(
            "SELECT id, nombre, stock FROM productos ORDER BY id"
        ).fetchall()


def find_product(product_id):
    """Busca un producto usando una consulta parametrizada."""
    with connect() as conn:
        return conn.execute(
            "SELECT id, nombre, stock FROM productos WHERE id = %s",
            (product_id,),
        ).fetchone()
