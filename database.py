from typing import Optional, Any
from psycopg2.extensions import connection as PgConnection
from psycopg2.extras import RealDictCursor


# =========================================
# USERS
# =========================================


def get_user(connection: PgConnection, user_id: int) -> Optional[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        return cursor.fetchone()


def get_users(connection: PgConnection) -> list[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT id, username, created_at, updated_at
            FROM users
            ORDER BY id DESC
        """)
        return cursor.fetchall()


def create_user(
    connection: PgConnection, username: str, hashed_password: str
) -> Optional[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            """
            INSERT INTO users (username, hashed_password)
            VALUES (%s, %s)
            RETURNING id, username, created_at, updated_at
        """,
            (username, hashed_password),
        )

        return cursor.fetchone()


def update_user(
    connection: PgConnection,
    user_id: int,
    username: Optional[str] = None,
    hashed_password: Optional[str] = None,
) -> Optional[dict]:
    fields = {}
    if username is not None:
        fields["username"] = username
    if hashed_password is not None:
        fields["hashed_password"] = hashed_password

    if not fields:
        return get_user(connection, user_id)

    set_clause = ", ".join(f"{field} = %s" for field in fields)

    values = list(fields.values()) + [user_id]

    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            f"""
            UPDATE users
            SET {set_clause}
            WHERE id = %s
            RETURNING id, username, created_at, updated_at
        """,
            values,
        )

        return cursor.fetchone()


def delete_user(connection: PgConnection, user_id: int) -> bool:
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        return cursor.rowcount > 0


# =========================================
# CATEGORIES
# =========================================


def get_category(connection: PgConnection, category_id: int) -> Optional[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("SELECT * FROM categories WHERE id = %s", (category_id,))
        return cursor.fetchone()


def get_categories(connection: PgConnection) -> list[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute("""
            SELECT *
            FROM categories
            ORDER BY id DESC
        """)
        return cursor.fetchall()


def create_category(
    connection: PgConnection, name: str, parent_id: Optional[int] = None
) -> Optional[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            """
            INSERT INTO categories (name, parent_id)
            VALUES (%s, %s)
            RETURNING *
        """,
            (name, parent_id),
        )

        return cursor.fetchone()


def update_category(
    connection: PgConnection,
    category_id: int,
    name: Optional[str] = None,
    parent_id: Any = ...,
) -> Optional[dict]:
    fields = {}

    if name is not None:
        fields["name"] = name

    if parent_id is not ...:
        fields["parent_id"] = parent_id

    if not fields:
        return get_category(connection, category_id)

    set_clause = ", ".join(f"{field} = %s" for field in fields)

    values = list(fields.values()) + [category_id]

    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            f"""
            UPDATE categories
            SET {set_clause}
            WHERE id = %s
            RETURNING *
        """,
            values,
        )

        return cursor.fetchone()


def delete_category(connection: PgConnection, category_id: int) -> bool:
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM categories WHERE id = %s", (category_id,))
        return cursor.rowcount > 0


# =========================================
# TASKS
# =========================================


def get_task(connection: PgConnection, task_id: int, user_id: int) -> Optional[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            """
            SELECT
                t.*,
                c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON c.id = t.category_id
            WHERE t.id = %s AND t.user_id = %s
        """,
            (task_id, user_id),
        )

        return cursor.fetchone()


def get_tasks(connection: PgConnection, user_id: int) -> list[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            """
            SELECT
                t.*,
                c.name AS category_name
            FROM tasks t
            LEFT JOIN categories c ON c.id = t.category_id
            WHERE t.user_id = %s
            ORDER BY t.created_at DESC
        """,
            (user_id,),
        )

        return cursor.fetchall()


def create_task(
    connection: PgConnection,
    name: str,
    user_id: int,
    description: Optional[str] = None,
    category_id: Optional[int] = None,
    status: str = "pending",
    priority: str = "medium",
) -> Optional[dict]:
    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            """
            INSERT INTO tasks (
                name,
                description,
                user_id,
                category_id,
                status,
                priority
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
        """,
            (name, description, user_id, category_id, status, priority),
        )

        return cursor.fetchone()


def update_task(
    connection: PgConnection,
    task_id: int,
    user_id: int,
    name: Optional[str] = None,
    description: Any = ...,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category_id: Any = ...,
) -> Optional[dict]:
    fields = {}

    if name is not None:
        fields["name"] = name

    if description is not ...:
        fields["description"] = description

    if status is not None:
        fields["status"] = status

    if priority is not None:
        fields["priority"] = priority

    if category_id is not ...:
        fields["category_id"] = category_id

    if not fields:
        return get_task(connection, task_id, user_id)

    set_clause = ", ".join(f"{field} = %s" for field in fields)

    values = list(fields.values()) + [task_id, user_id]

    with connection.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(
            f"""
            UPDATE tasks
            SET {set_clause}
            WHERE id = %s AND user_id = %s
            RETURNING *
        """,
            values,
        )

        return cursor.fetchone()


def delete_task(connection: PgConnection, task_id: int, user_id: int) -> bool:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM tasks
            WHERE id = %s AND user_id = %s
        """,
            (task_id, user_id),
        )

        return cursor.rowcount > 0
