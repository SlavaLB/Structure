import sys
import psycopg2
import random
from datetime import date, timedelta
from psycopg2.extras import execute_batch

# Параметры подключения
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'company_db',
    'user': 'root',
    'password': 'password'
}


def create_connection():
    """Создание подключения к БД"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.autocommit = False
        print("Успешное подключение к PostgreSQL")
        return conn
    except Exception as e:
        print(f"Ошибка подключения: {e}")
        sys.exit(1)


def check_data_exists(conn):
    """Проверяем, есть ли уже данные"""
    cursor = conn.cursor()

    # Проверяем отделы
    cursor.execute("SELECT COUNT(*) FROM company_structure_department")
    dept_count = cursor.fetchone()[0]

    # Проверяем сотрудников
    cursor.execute("SELECT COUNT(*) FROM company_structure_employee")
    emp_count = cursor.fetchone()[0]

    cursor.close()

    return dept_count > 0 and emp_count > 1000


def create_departments(conn):
    """Создание 25 отделов с иерархией"""
    print("Создаем отделы...")

    cursor = conn.cursor()

    # Очищаем таблицы (если нужно начать с чистого листа)
    cursor.execute("DELETE FROM company_structure_employee")
    cursor.execute("DELETE FROM company_structure_department")

    # Уровень 1 - корневые отделы (5 отделов)
    level1_ids = []
    for i in range(1, 6):
        cursor.execute("""
            INSERT INTO company_structure_department (name, parent_id, level, created_at)
            VALUES (%s, NULL, %s, NOW())
            RETURNING id
        """, (f"Департамент {i}", 1))
        dept_id = cursor.fetchone()[0]
        level1_ids.append(dept_id)
        print(f"  Создан: Департамент {i} (ID: {dept_id}, уровень: 1)")

    # Уровень 2 - по 2 отдела на каждый родительский (5*2 = 10)
    level2_ids = []
    for parent_id in level1_ids:
        for j in range(1, 3):
            cursor.execute("""
                INSERT INTO company_structure_department (name, parent_id, level, created_at)
                VALUES (%s, %s, %s, NOW())
                RETURNING id
            """, (f"Отдел {parent_id}.{j}", parent_id, 2))
            dept_id = cursor.fetchone()[0]
            level2_ids.append(dept_id)
            print(f"  Создан: Отдел {parent_id}.{j} (ID: {dept_id}, уровень: 2)")

    # Уровень 3 - по 1 отделу на каждый уровень 2 (10*1 = 10)
    level3_ids = []
    for parent_id in level2_ids:
        cursor.execute("""
            INSERT INTO company_structure_department (name, parent_id, level, created_at)
            VALUES (%s, %s, %s, NOW())
            RETURNING id
        """, (f"Группа {parent_id}", parent_id, 3))
        dept_id = cursor.fetchone()[0]
        level3_ids.append(dept_id)
        print(f"  Создан: Группа {parent_id} (ID: {dept_id}, уровень: 3)")

    # Уровень 4 - по 2 отдела на каждый уровень 3 (10*2 = 20, но нам нужно всего 25)
    # Создаем только 5 отделов 4 уровня, чтобы получить 25 в сумме
    level4_ids = []
    for i, parent_id in enumerate(level3_ids[:5]):  # Берем только первые 5
        cursor.execute("""
            INSERT INTO company_structure_department (name, parent_id, level, created_at)
            VALUES (%s, %s, %s, NOW())
            RETURNING id
        """, (f"Подразделение {parent_id}", parent_id, 4))
        dept_id = cursor.fetchone()[0]
        level4_ids.append(dept_id)
        print(f"  Создан: Подразделение {parent_id} (ID: {dept_id}, уровень: 4)")

    # Уровень 5 - 5 отделов
    for i, parent_id in enumerate(level4_ids):
        cursor.execute("""
            INSERT INTO company_structure_department (name, parent_id, level, created_at)
            VALUES (%s, %s, %s, NOW())
            RETURNING id
        """, (f"Команда {parent_id}", parent_id, 5))
        dept_id = cursor.fetchone()[0]
        print(f"  Создан: Команда {parent_id} (ID: {dept_id}, уровень: 5)")

    cursor.close()

    # Получаем все ID отделов
    cursor = conn.cursor()
    cursor.execute("SELECT id, level FROM company_structure_department")
    all_depts = cursor.fetchall()
    cursor.close()

    print(f"Всего создано отделов: {len(all_depts)}")
    return all_depts


def create_employees(conn, departments):
    """Создание 50,000 сотрудников"""
    print("\nСоздаем сотрудников...")

    cursor = conn.cursor()

    # Списки для генерации данных
    positions = [
        "Директор", "Менеджер", "Разработчик", "Аналитик", "Бухгалтер",
        "Тестировщик", "Дизайнер", "Маркетолог", "HR", "Администратор"
    ]

    first_names = ["Иван", "Алексей", "Сергей", "Дмитрий", "Андрей",
                   "Мария", "Анна", "Елена", "Ольга", "Наталья"]
    last_names = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов",
                  "Васильев", "Попов", "Соколов", "Лебедев", "Козлов"]
    middle_names = ["Иванович", "Алексеевич", "Сергеевич", "Дмитриевич",
                    "Андреевич", "Ивановна", "Алексеевна", "Сергеевна"]

    # SQL для вставки
    insert_sql = """
        INSERT INTO company_structure_employee 
        (full_name, position, hire_date, salary, department_id, email, phone, created_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
    """

    total_employees = 50000
    batch_size = 1000
    created = 0

    # Генерируем и вставляем данные пачками
    while created < total_employees:
        batch_data = []

        for _ in range(batch_size):
            if created >= total_employees:
                break

            # Случайный отдел
            dept_id, dept_level = random.choice(departments)

            # ФИО
            full_name = f"{random.choice(last_names)} {random.choice(first_names)} {random.choice(middle_names)}"

            # Должность
            position = random.choice(positions)

            # Дата приема (давность зависит от уровня отдела)
            days_ago = random.randint(1, (6 - dept_level) * 365)  # Верхние уровни - старее
            hire_date = date.today() - timedelta(days=days_ago)

            # Зарплата (зависит от уровня отдела)
            base_salary = 30000 + dept_level * 10000
            salary = random.randint(base_salary, base_salary * 10)

            # Email
            email = f"employee{created + 1}@department{dept_id}.com"

            # Телефон
            phone = f"+7{random.randint(9000000000, 9999999999)}"

            batch_data.append((
                full_name,
                position,
                hire_date,
                salary,
                dept_id,
                email,
                phone
            ))

            created += 1

        # Массовая вставка пачки
        execute_batch(cursor, insert_sql, batch_data)
        conn.commit()

        if created % 5000 == 0:
            print(f"  Создано сотрудников: {created}/{total_employees}")

    cursor.close()
    print(f"Всего создано сотрудников: {created}")


def create_test_data():
    """Основная функция создания тестовых данных"""
    print("=== Генерация тестовых данных ===")

    conn = None
    try:
        conn = create_connection()

        # Проверяем, есть ли уже данные
        if check_data_exists(conn):
            print("Данные уже существуют, пропускаем...")
            return

        # Создаем отделы
        departments = create_departments(conn)

        # Создаем сотрудников
        create_employees(conn, departments)

        print(f"\n✅ Готово!")
        print(f"   Отделов: {len(departments)}")
        print(f"   Сотрудников: 50000")

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()
            print("Соединение с БД закрыто")


if __name__ == "__main__":
    create_test_data()
