
from typing import Dict, List, Any

from src.api_hh import HHVacanciesAPI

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
company_vacancies_dict: Dict[str, List[Dict[str, Any]]] = {}

# Проходим по списку компаний
for company in company_names:
    result = api.get_company_vacancies(company)
    company_vacancies_dict.update(result)

print(len(company_vacancies_dict))

for company, vacancies in company_vacancies_dict.items():
    print(f"{company}: {len(vacancies)} вакансий")
