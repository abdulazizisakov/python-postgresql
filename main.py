import psycopg2

from config import settings


def main():
    connection = psycopg2.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_pass,
        dbname=settings.db_name,
    )

    cursor = connection.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INT, name TEXT);")

    connection.commit()

    cursor.close()
    connection.close()


if __name__ == "__main__":
    main()
