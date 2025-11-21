import requests
from typing import List, Optional, Dict, Any

class HHVacanciesAPI:
    def __init__(self) -> None:
        self.__base_url: str = 'https://api.hh.ru'
        self.__headers: Dict[str, str] = {'User-Agent': 'MyVacancyApp'}

    def get_vacancies_url_by_name(self, company_name: str) -> Optional[str]:
        """
        Ищет работодателя по названию и возвращает его vacancies_url.
        """
        search_url: str = f"{self.__base_url}/employers"
        params: Dict[str, Any] = {
            'text': company_name,
            'per_page': 50,
            'page': 0
        }
        response: requests.Response = requests.get(search_url, headers=self.__headers, params=params)
        if response.status_code == 200:
            data = response.json()
            for item in data.get('items', []):
                if item.get('name') == company_name:
                    return item.get('vacancies_url')
        else:
            print(f"Ошибка запроса: {response.status_code}")
        return None

    def get_vacancies_by_url(self, vacancies_url: str) -> List[Dict[str, Any]]:
        """
        Получает все вакансии по URL
        """
        vacancies: List[Dict[str, Any]] = []
        page: int = 0
        per_page: int = 100
        while True:
            params: Dict[str, int] = {
                'page': page,
                'per_page': per_page
            }
            response: requests.Response = requests.get(vacancies_url, headers=self.__headers, params=params)
            if response.status_code != 200:
                print(f"Ошибка при получении вакансий: {response.status_code}")
                break
            data = response.json()
            vacancies.extend(data.get('items', []))
            pages: int = data.get('pages', 0)
            if page + 1 >= pages:
                break
            page += 1
        return vacancies

    def get_company_vacancies(self, company_name: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Получает вакансии для компании и возвращает словарь с названием компании и списком вакансий.
        """
        data = self.get_vacancies_url_by_name(company_name)
        if data:
            vacancies = self.get_vacancies_by_url(data)
            return {company_name: vacancies}
        else:
            return {company_name: []}

