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
    print("PostgreSQL connected!")

    connection.close()


if __name__ == "__main__":
    main()
