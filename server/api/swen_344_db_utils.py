import os
import sqlite3

# 2026: the original read the PostgreSQL host, database, user and password
# from a committed db.yml file. The connection settings now come from
# environment variables (see .env.example). If DB_HOST is not set, the app
# uses a local SQLite file with the same table and demo rows, so it runs
# without a database server.
SQLITE_PATH = os.environ.get('SQLITE_PATH',
                             os.path.join(os.path.dirname(__file__), '..', 'club_demo.db'))


def use_postgres():
    return bool(os.environ.get('DB_HOST'))


def connect():
    if not use_postgres():
        return sqlite3.connect(SQLITE_PATH)

    import psycopg2
    return psycopg2.connect(dbname=os.environ.get('DB_NAME', 'swen344'),
                            user=os.environ.get('DB_USER', 'swen344'),
                            password=os.environ.get('DB_PASSWORD', ''),
                            host=os.environ['DB_HOST'],
                            port=os.environ.get('DB_PORT', '5432'))

def exec_sql_file(path):
    if not use_postgres():
        # SQLite needs its own copy of the schema (no SERIAL, no CASCADE).
        path = path.replace('.sql', '_sqlite.sql')
    full_path = os.path.join(os.path.dirname(__file__), f'{path}')
    conn = connect()
    cur = conn.cursor()
    with open(full_path, 'r') as file:
        if use_postgres():
            cur.execute(file.read())
        else:
            conn.executescript(file.read())
    conn.commit()
    conn.close()

def exec_get_one(sql, args={}):
    conn = connect()
    cur = conn.cursor()
    cur.execute(sql, args)
    one = cur.fetchone()
    conn.close()
    return one

def exec_get_all(sql, args={}):
    conn = connect()
    cur = conn.cursor()
    cur.execute(sql, args)
    # https://www.psycopg.org/docs/cursor.html#cursor.fetchall
    list_of_tuples = cur.fetchall()
    conn.close()
    return list_of_tuples

def exec_commit(sql, args={}):
    #print("exec_commit:\n" + sql+"\n")
    conn = connect()
    cur = conn.cursor()
    result = cur.execute(sql, args)
    conn.commit()
    conn.close()
    return result

