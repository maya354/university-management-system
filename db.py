import psycopg2

def get_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="university",
        user="postgres",
        password="db797f59cb0b5"
    )
    return conn
