from hashlib import sha256
from pprint import pprint

import psycopg2

from config import settings
from tables import create_tables
from database import (
    get_user,
    get_users,
    create_user,
)


def register(conntection):
    username = input("username: ")
    password = input("password: ")

    user = create_user(
        connection=connection,
        username=username,
        hashed_password=sha256(password.encode()).hexdigest(),
    )
    connection.commit()


def main():
    connection = psycopg2.connect(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_pass,
        dbname=settings.db_name,
    )

    create_tables(connection)

    user = dict(get_user(connection, 3))

    pprint(user)

    connection.close()


if __name__ == "__main__":
    main()
