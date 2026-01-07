import psycopg2
from src.api_hh import HHVacanciesAPI

# Подключение к базе данных
conn = psycopg2.connect(dbname="postgres", user="postgres", password="skyfall", host="localhost", port="5432")
cur = conn.cursor()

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
