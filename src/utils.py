from typing import Dict, List, Any
from src.api_hh import HHVacanciesAPI

# Список компаний
company_names = [
    'Яндекс',
    'Яндекс.Еда',
    'Газпромбанк',
    'Авито',
    'Яндекс.Доставка',
    'СДЭК',
    'Ozon',
    'VK',
    'Пятёрочка',
    'Lamoda'
]

api = HHVacanciesAPI()


def get_company_vacancies(company_name: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Получает вакансии для компании и возвращает словарь с названием компании и списком вакансий.
    """
    url = api.get_vacancies_url_by_name(company_name)
    if url:
        vacancies = api.get_vacancies_by_url(url)
        return {company_name: vacancies}
    else:
        return {company_name: []}


all_companies_data = {}

for company in company_names:
    company_data = get_company_vacancies(company)
    vacancies = company_data.get(company, [])
    vacancies_dict = {}
    for vacancy in vacancies:
        salary = vacancy.get("salary")
        params = [
            vacancy.get("link"),
            salary.get("from") if salary else None,
            salary.get("to") if salary else None,
        ]
        title = vacancy.get("title")
        vacancies_dict[title] = params
    all_companies_data[company] = [vacancies_dict]

print(all_companies_data)

