import json
import mysql.connector


def make_connection():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='actowiz',
        database='LANDS_END'
    )
    return conn


def create_table(table_name: str):
    create_query = f'''
    CREATE TABLE IF NOT EXISTS {table_name}(
        id INT AUTO_INCREMENT PRIMARY KEY,
        product_id BIGINT,
        product_name TEXT,
        product_url TEXT,
        brand VARCHAR(255),
        variants JSON
    )
    '''

    conn = make_connection()
    cursor = conn.cursor()
    cursor.execute(create_query)
    conn.commit()
    conn.close()


def insert_into_db(table_name: str, data: dict):
    data = data.copy()

 
    data['variants'] = json.dumps(data.get('variants', []), ensure_ascii=False)

    cols = ",".join(data.keys())
    vals = ",".join(["%s"] * len(data))
    q = f"INSERT INTO {table_name} ({cols}) VALUES ({vals})"

    conn = make_connection()
    cursor = conn.cursor()
    cursor.execute(q, tuple(data.values()))
    conn.commit()
    conn.close()