import psycopg

def get_connection():
    return psycopg.connect(
        host="localhost",
        dbname="university1",  
        user="postgres",
        password="postgres123"
    )
