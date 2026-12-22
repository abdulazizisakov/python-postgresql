from psycopg2.extensions import connection as PgConnection


def create_tables(connection: PgConnection) -> None:
    with connection.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                username VARCHAR(150) NOT NULL UNIQUE,
                hashed_password TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS categories (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name VARCHAR(150) NOT NULL,
                parent_id BIGINT REFERENCES categories(id)
                    ON DELETE RESTRICT,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                CHECK (parent_id IS NULL OR parent_id <> id)
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                status VARCHAR(20) NOT NULL DEFAULT 'pending',
                priority VARCHAR(20) NOT NULL DEFAULT 'medium',
                user_id BIGINT NOT NULL REFERENCES users(id)
                    ON DELETE CASCADE,
                category_id BIGINT REFERENCES categories(id)
                    ON DELETE SET NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

                CHECK (
                    status IN (
                        'pending',
                        'in_progress',
                        'completed',
                        'cancelled'
                    )
                ),

                CHECK (
                    priority IN (
                        'low',
                        'medium',
                        'high',
                        'urgent'
                    )
                )
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_user_id
                ON tasks(user_id);

            CREATE INDEX IF NOT EXISTS idx_tasks_category_id
                ON tasks(category_id);

            CREATE INDEX IF NOT EXISTS idx_tasks_user_status
                ON tasks(user_id, status);

            CREATE INDEX IF NOT EXISTS idx_categories_parent_id
                ON categories(parent_id);
        """)

    connection.commit()
