import pymysql

# Ket noi den MySQL container
connection = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="rootpass",
    database="sourcedb",
    charset="utf8mb4",
    autocommit=False
)

try:
    with connection.cursor() as cursor:
        # Kiem tra du lieu hien tai
        tables = ["users", "posts", "comments", "tags"]
        counts = {}

        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]

        if any(counts.values()):
            print("Database da co du lieu, khong them de tranh trung lap.")
            print(counts)
        else:
            print("Bat dau tao du lieu...")

            # 1. Tao 1000 users
            users = [
                (
                    f"user{i}",
                    f"user{i}@example.com",
                    f"User {i}",
                    ["active", "inactive", "suspended"][i % 3]
                )
                for i in range(1, 1001)
            ]

            cursor.executemany(
                """
                INSERT INTO users (username, email, full_name, status)
                VALUES (%s, %s, %s, %s)
                """,
                users
            )
            print("Da tao 1000 users")

            # 2. Tao 5000 posts
            posts = [
                (
                    ((i - 1) % 1000) + 1,
                    f"Post title {i}",
                    f"This is the content of post number {i}.",
                    ["draft", "published", "archived"][i % 3],
                    i * 10
                )
                for i in range(1, 5001)
            ]

            cursor.executemany(
                """
                INSERT INTO posts
                    (user_id, title, content, status, view_count)
                VALUES (%s, %s, %s, %s, %s)
                """,
                posts
            )
            print("Da tao 5000 posts")

            # 3. Tao 10000 comments
            comments = [
                (
                    ((i - 1) % 5000) + 1,
                    ((i - 1) % 1000) + 1,
                    f"This is comment number {i}."
                )
                for i in range(1, 10001)
            ]

            cursor.executemany(
                """
                INSERT INTO comments (post_id, user_id, content)
                VALUES (%s, %s, %s)
                """,
                comments
            )
            print("Da tao 10000 comments")

            # 4. Tao 100 tags
            tags = [
                (f"tag{i}", i * 10)
                for i in range(1, 101)
            ]

            cursor.executemany(
                """
                INSERT INTO tags (name, post_count)
                VALUES (%s, %s)
                """,
                tags
            )
            print("Da tao 100 tags")

            connection.commit()
            print("\nHoan tat tao du lieu!")

except Exception as error:
    connection.rollback()
    print("Loi:", error)

finally:
    connection.close()
