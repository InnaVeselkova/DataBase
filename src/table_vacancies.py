
import psycopg2.extras

from src.utils import processed_data

# Подключение к базе данных
conn = psycopg2.connect(
    dbname="postgres",
    user="postgres",
    password="skyfall",
    host="localhost",
    port="5432"
)
cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
# Получаем все существующие работодатели и их ID
cur.execute("SELECT id, name FROM employers")
employers_dict = {row['name']: row['id'] for row in cur.fetchall()}

jobs_inserted = 0  # счётчик вставленных вакансий

for company_name, vacancies in processed_data.items():
    # Находим employer_id по названию компании
    employer_id = employers_dict.get(company_name)
    if employer_id is None:
        print(f"Внимание: Компания '{company_name}' не найдена в таблице employers.")
        continue  # пропускаем, если компании нет

    for vacancy in vacancies:
        cur.execute("""
            INSERT INTO vacancies (emloyer_id, company_name, vacancy, salary_from, salary_to)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            employer_id,
            company_name,
            vacancy['title'],
            vacancy['salary_from'],
            vacancy['salary_to']
        ))
        jobs_inserted += 1

print(f"Всего вакансий вставлено: {jobs_inserted}")

# Закрываем курсор и соединение
cur.close()
conn.close()