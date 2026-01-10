import psycopg2
import os
from src.api_hh import HHVacanciesAPI
from dotenv import load_dotenv

load_dotenv()

# Подключение к базе данных
conn = psycopg2.connect(
    dbname=os.getenv("dbname"),
    user=os.getenv("user"),
    password=os.getenv("password"),
    host=os.getenv("host"),
    port=os.getenv("port")
)
cur = conn.cursor()

# Создание таблицы employers
create_table_query = """
CREATE TABLE IF NOT EXISTS employers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    vacancies_url TEXT
);
"""

cur.execute(create_table_query)
conn.commit()  #


company_names = [
    "Яндекс.Еда",
    "Яндекс",
    "Газпромбанк",
    "Авито",
    "Яндекс.Доставка",
    "СДЭК",
    "Ozon",
    "VK",
    "Пятёрочка",
    "Lamoda",
]
api = HHVacanciesAPI()

for company_name in company_names:
    vacancies_url = api.get_vacancies_url_by_name(company_name)

    # Вставляем запись с company_name и vacancies_url, получаем id
    cur.execute(
        """
        INSERT INTO employers (name, vacancies_url)
        VALUES (%s, %s)
        RETURNING id;
        """,
        (company_name, vacancies_url),
    )

    result = cur.fetchone()
    conn.commit()  # Сохраняем транзакцию

    if result:
        employer_id = result[0]
        print(f"Вставлен работодатель '{company_name}' с id: {employer_id}")
    else:
        print(f"Не удалось вставить работодателя '{company_name}'")

# Проверка общего количества записей
cur.execute("SELECT COUNT(*) FROM employers;")
total = cur.fetchone()[0]
print("Всего работодателей в таблице:", total)

cur.close()
conn.close()
