
import logging
from typing import Dict, List, Any
from src.api_hh import HHVacanciesAPI

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

api = HHVacanciesAPI()

def get_company_vacancies(company_name: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Получает вакансии для компании и возвращает словарь с названием компании и списком вакансий.
    """
    logging.info(f"Начинаем получение вакансий для компании: {company_name}")
    url = api.get_vacancies_url_by_name(company_name)
    if url:
        logging.info(f"URL для компании {company_name} найден: {url}")
        vacancies = api.get_vacancies_by_url(url)
        return {company_name: vacancies}
    else:
        logging.warning(f"URL для компании {company_name} не найден")
        return {company_name: []}

if __name__ == "__main__":
    company_name = "СДЭК"
    vacancies_dict = get_company_vacancies(company_name)
    logging.info(f"Общая обработка для {company_name} завершена за {end_time - start_time:.2f} секунд")