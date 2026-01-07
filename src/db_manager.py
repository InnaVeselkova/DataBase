from typing import List, Dict, Any

import psycopg2
from psycopg2.extras import DictCursor


class DBManager:
    def __init__(self):
        self.connection = psycopg2.connect(
            dbname="postgres", user="postgres", password="skyfall", host="localhost", port="5432"
        )
        self.connection.autocommit = True
        self.cursor = self.connection.cursor(cursor_factory=DictCursor)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """
        Возвращает список компаний и количество вакансий у каждой компании.
        """
        query = """
        SELECT c.name, COUNT(v.id) AS vacancies_count
        FROM employers c
        JOIN vacancies v ON c.id = v.employer_id
        GROUP BY c.name;
        """
        self.cursor.execute(query)
        result = self.cursor.fetchall()
        return [{"name": row["name"], "vacancies_count": row["vacancies_count"]} for row in result]

    def get_salary_for_each_vacancy(self) -> List[Dict[str, Any]]:
        """
        Возвращает список со средними зарплатами для каждой вакансии,
        включая название компании, название вакансии и ссылку на вакансию.
        """
        query = """
                SELECT v.id, 
                       v.vacancy AS vacancy_name, 
                       v.salary_from, 
                       v.salary_to,
                       e.name AS employer_name, 
                       v.url  AS vacancy_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id; 
                """

        self.cursor.execute(query)
        result = list(self.cursor.fetchall())

        salaries = []

        for row in result:
            vacancy_id = row[0]  # id вакансии
            vacancy_name = row[1]  # название вакансии
            salary_from = row[2]  # минимальная зарплата
            salary_to = row[3]  # максимальная зарплата
            employer_name = row[4]  # название компании
            employer_url = row[5]  # ссылка на компанию

            # Преобразование зарплаты в числовой тип, если это возможно
            if salary_from is not None:
                salary_from = float(salary_from)  # Преобразовываем в float
            if salary_to is not None:
                salary_to = float(salary_to)

            # Расчет средней зарплаты для вакансии
            if salary_from is not None and salary_to is not None:
                average_salary = (salary_from + salary_to) / 2
            elif salary_from is not None:
                average_salary = salary_from
            elif salary_to is not None:
                average_salary = salary_to
            else:
                average_salary = None

            # Сохранение результата в список
            salaries.append(
                {
                    "vacancy_id": vacancy_id,
                    "vacancy_name": vacancy_name,
                    "average_salary": average_salary,
                    "employer_name": employer_name,
                    "employer_url": employer_url,
                }
            )

        return salaries

    def get_avg_salary_by_vacancy_name(self, vacancy: str) -> Dict[str, Any]:
        """
        Получает среднюю зарплату для указанной вакансии по её названию.

        :param vacancy: Название вакансии
        :return: Словарь с названием вакансии и средней зарплатой
        """
        query = """
                SELECT v.vacancy                                                              AS vacancy_name,
                       AVG((CAST(v.salary_from AS FLOAT) + CAST(v.salary_to AS FLOAT)) / 2.0) AS avg_salary
                FROM vacancies v
                WHERE v.vacancy = %s \
                  AND (v.salary_from IS NOT NULL OR v.salary_to IS NOT NULL)
                GROUP BY v.vacancy; \
                """

        self.cursor.execute(query, (vacancy,))
        result = self.cursor.fetchone()

        if result:
            avg_salary = result["avg_salary"]
            return {"vacancy_name": vacancy, "average_salary": round(avg_salary, 2) if avg_salary is not None else 0.0}
        else:
            return {"vacancy_name": "Не найдена", "average_salary": 0.0}

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям.
        """
        query = """
                SELECT v.vacancy AS vacancy_name,
                       v.salary_from,
                       v.salary_to
                FROM vacancies v
                WHERE (CASE
                WHEN v.salary_from IS NOT NULL AND v.salary_to IS NOT NULL
                THEN (CAST(v.salary_from AS FLOAT) + CAST(v.salary_to AS FLOAT)) / 2.0
                WHEN v.salary_from IS NOT NULL THEN CAST(v.salary_from AS FLOAT)
                WHEN v.salary_to IS NOT NULL THEN CAST(v.salary_to AS FLOAT)
                ELSE 0
                END) > (SELECT AVG((CAST(salary_from AS FLOAT) + CAST(salary_to AS FLOAT)) / 2.0) 
                FROM vacancies 
                WHERE salary_from IS NOT NULL \
                OR salary_to IS NOT NULL); \
                """

        self.cursor.execute(query)
        result = self.cursor.fetchall()

        vacancies = []
        for row in result:
            vacancies.append(
                {
                    "vacancy_name": row["vacancy_name"],
                    "salary_from": row["salary_from"],
                    "salary_to": row["salary_to"],
                }
            )

        return vacancies

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий, в названии которых содержится заданное слово.

        """
        query = """
                SELECT v.vacancy AS vacancy_name,
                       v.salary_from,
                       v.salary_to
                FROM vacancies v
                WHERE v.vacancy ILIKE %s; \
                """

        # Форматируем ключевое слово с подстановочными знаками
        search_keyword = f"%{keyword}%"

        self.cursor.execute(query, (search_keyword,))
        result = self.cursor.fetchall()

        vacancies = []
        for row in result:
            vacancies.append(
                {
                    "vacancy_name": row["vacancy_name"],
                    "salary_from": row["salary_from"],
                    "salary_to": row["salary_to"],
                }
            )

        return vacancies
