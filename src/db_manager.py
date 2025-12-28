from typing import List, Dict, Any

import psycopg2
from psycopg2.extras import DictCursor

class DBManager:
    def __init__(self, db_name: str, user: str, password: str, host: str='localhost', port: int=5432):
        self.connection = psycopg2.connect(
            dbname=db_name,
            user=user,
            password=password,
            host=host,
            port=port
        )
        self.connection.autocommit = True
        self.cursor = self.connection.cursor(cursor_factory=DictCursor)

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """
        Возвращает список компаний и количество вакансий у каждой компании.
        """
        query = """
        SELECT company_name, COUNT(*) AS vacancies_count
        FROM vacancies
        GROUP BY company_name;
        """
        self.cursor.execute(query)
        result = self.cursor.fetchall()
        return [{'company_name': row['company_name'], 'vacancies_count': row['vacancies_count']} for row in result]

    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """
        Возвращает список всех вакансий с названием компании, название вакансии, зарплатой и ссылкой.
        """
        query = """
        SELECT company_name, vacancy_title, salary, vacancy_url
        FROM vacancies;
        """
        self.cursor.execute(query)
        result = self.cursor.fetchall()
        return [{
            'company_name': row['company_name'],
            'vacancy_title': row['vacancy_title'],
            'salary': row['salary'],
            'vacancy_url': row['vacancy_url']
        } for row in result]

    def get_avg_salary(self) -> float:
        """
        Возвращает среднюю зарплату по всем вакансиям.
        """
        query = """
        SELECT AVG(salary) AS average_salary
        FROM vacancies
        WHERE salary IS NOT NULL;
        """
        self.cursor.execute(query)
        result = self.cursor.fetchone()
        return result['average_salary'] if result['average_salary'] is not None else 0.0

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Возвращает список вакансий, зарплата которых выше средней.
        """
        avg_salary = self.get_avg_salary()
        query = """
        SELECT company_name, vacancy_title, salary, vacancy_url
        FROM vacancies
        WHERE salary > %s;
        """
        self.cursor.execute(query, (avg_salary,))
        result = self.cursor.fetchall()
        return [{
            'company_name': row['company_name'],
            'vacancy_title': row['vacancy_title'],
            'salary': row['salary'],
            'vacancy_url': row['vacancy_url']
        } for row in result]

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Возвращает список вакансий, в названии которых содержится слово (или слова).
        """
        pattern = f"%{keyword}%"
        query = """
        SELECT company_name, vacancy_title, salary, vacancy_url
        FROM vacancies
        WHERE vacancy_title ILIKE %s;
        """
        self.cursor.execute(query, (pattern,))
        result = self.cursor.fetchall()
        return [{
            'company_name': row['company_name'],
            'vacancy_title': row['vacancy_title'],
            'salary': row['salary'],
            'vacancy_url': row['vacancy_url']
        } for row in result]

    def close(self):
        self.cursor.close()
        self.connection.close()
