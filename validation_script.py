"""Muc e: kiem tra du lieu sau khi dong bo MySQL -> PostgreSQL.

Chay: python validation_script.py   (cac container mysql, postgresql dang chay)
Ma thoat: 0 = tat ca dat, 1 = co muc khong dat, 2 = khong truy van duoc.
"""
import subprocess
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

TABLES = ["users", "posts", "comments", "tags"]

# Truy van ben trong container nen khong can cai them thu vien Python
MYSQL = ["docker", "exec", "-i", "mysql", "sh", "-c",
         "MYSQL_PWD=$MYSQL_ROOT_PASSWORD exec mysql -uroot -N -B sourcedb"]
POSTGRES = ["docker", "exec", "-i", "postgresql", "psql", "-U", "postgres",
            "-d", "targetdb", "-t", "-A", "-F", "\t", "-v", "ON_ERROR_STOP=1"]


def query(command, sql):
    """Chay mot cau SQL, tra ve danh sach cac dong (moi dong la list cot)."""
    result = subprocess.run(command, input=sql, capture_output=True,
                            text=True, encoding="utf-8")
    if result.returncode != 0:
        print(f"Loi truy van: {result.stderr.strip()}")
        sys.exit(2)
    return [line.split("\t") for line in result.stdout.splitlines() if line]


def report(passed, message):
    print(f"  [{'PASS' if passed else 'FAIL'}] {message}")
    return passed


def check_row_counts():
    print("\n1. So dong o moi bang")
    results = []
    for table in TABLES:
        sql = f"SELECT COUNT(*) FROM {table};"
        source = int(query(MYSQL, sql)[0][0])
        target = int(query(POSTGRES, sql)[0][0])
        results.append(report(
            source == target,
            f"{table:<9} MySQL={source:<7} PostgreSQL={target:<7} "
            f"chenh lech={source - target}"))
    return results


def check_references():
    print("\n2. Toan ven tham chieu tren PostgreSQL")
    # (bang con, cot khoa ngoai, bang cha)
    relations = [("posts", "user_id", "users"),
                 ("comments", "post_id", "posts")]
    results = []
    for child, column, parent in relations:
        sql = (f"SELECT COUNT(*) FROM {child} c WHERE NOT EXISTS "
               f"(SELECT 1 FROM {parent} p WHERE p.id = c.{column});")
        orphans = int(query(POSTGRES, sql)[0][0])
        results.append(report(
            orphans == 0,
            f"{child}.{column} -> {parent}.id: {orphans} dong khong hop le"))
    return results


def check_not_null():
    print("\n3. Gia tri NULL trong cac cot NOT NULL tren PostgreSQL")
    # Lay danh sach cot tu information_schema thay vi liet ke thu cong
    names = ", ".join(f"'{t}'" for t in TABLES)
    columns = query(POSTGRES, f"""
        SELECT table_name, column_name FROM information_schema.columns
        WHERE table_schema = 'public' AND is_nullable = 'NO'
          AND table_name IN ({names})
        ORDER BY table_name, ordinal_position;""")
    if not columns:
        return [report(False, "Khong tim thay cot NOT NULL nao (thieu schema?)")]
    results = []
    for table, column in columns:
        sql = f"SELECT COUNT(*) FROM {table} WHERE {column} IS NULL;"
        nulls = int(query(POSTGRES, sql)[0][0])
        results.append(report(nulls == 0, f"{table}.{column}: {nulls} gia tri NULL"))
    return results


def main():
    print(f"Thoi diem kiem tra: {datetime.now():%Y-%m-%d %H:%M:%S}")
    results = check_row_counts() + check_references() + check_not_null()
    failed = results.count(False)
    print(f"\nKet qua: {len(results) - failed}/{len(results)} muc dat")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
