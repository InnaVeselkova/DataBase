import logging
import os
from dotenv import load_dotenv
import psycopg2.extras
import psycopg2.extras
from src.utils import get_company_vacancies

load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

company_names = [
    "СДЭК",
    "Яндекс",
    "Яндекс.Еда",
    "Газпромбанк",
    "Авито",
    "Яндекс.Доставка",
    "Ozon",
    "VK",
    "Пятёрочка",
    "Lamoda",
]
# Подключение к базе
conn = psycopg2.connect(
    dbname=os.getenv("dbname"),
    user=os.getenv("user"),
    password=os.getenv("password"),
    host=os.getenv("host"),
    port=os.getenv("port")
)
cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

# Создание таблицы
create_table_query = """
CREATE TABLE IF NOT EXISTS vacancies (
    id SERIAL PRIMARY KEY,
    employer_id INTEGER NOT NULL,
    company_name VARCHAR(255) NOT NULL,
    vacancy VARCHAR(255) NOT NULL,
    salary_from INTEGER,
    salary_to INTEGER,
    url TEXT,
);
"""

cur.execute(create_table_query)
conn.commit()

# Собираем данные о вакансиях для каждой компании
for company in company_names:
    logging.info(f"Начинаем сбор вакансий для компании: {company}")
    company_data = get_company_vacancies(company)
    vacancies = company_data.get(company)
    vacancies = [vacancy for vacancy in vacancies if vacancy is not None]
    vacancies_dict = {}

    for vacancy in vacancies:
        if vacancy.get("salary") is not None:
            title = vacancy.get("name")

            # Создаем словарь для описания вакансии
            vacancy_data = {
                "salary_from": vacancy.get("salary", {}).get("from"),
                "salary_to": vacancy.get("salary", {}).get("to"),
                "vac_url": vacancy.get("url"),
            }
            if title not in vacancies_dict:
                vacancies_dict[title] = []

            vacancies_dict[title].append(vacancy_data)

    logging.info(f"Собрано {len(vacancies)} вакансий для {company}")

    # Получаем всех работодателей
    cur.execute("SELECT id, name FROM employers")
    employers_dict = {row["name"]: row["id"] for row in cur.fetchall()}
    employer_id = employers_dict.get(company)

    # Обработка и вставка данных
    logging.info(f"Обработка вакансий компании")

    vacancy_params = []
    for title, data in vacancies_dict.items():
        for vacancy in data:
            salary_from = vacancy["salary_from"]
            salary_to = vacancy["salary_to"]
            url = vacancy["vac_url"]
            vacancy_params.append((employer_id, company, title, salary_from, salary_to, url))

    # Массовая вставка
    try:
        cur.executemany(
            """
            INSERT INTO vacancies (employer_id, company_name, vacancy, salary_from, salary_to, url)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            vacancy_params,
        )
        inserted_count = len(vacancy_params)
        logging.info(f"Вставлено {inserted_count} вакансий для {company}")
    except Exception as e:
        logging.error(f"Ошибка при вставке вакансий компании {company}: {e}")

    # Финальный лог

    logging.info(f"Обработка завершена")

    cur.close()
    conn.commit()
    conn.close()
