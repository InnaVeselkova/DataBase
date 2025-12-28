
from src.db_manager import DBManager


db = DBManager(db_name='postgres', user='postgres', password='skyfall')
# вызовы методов
db.get_companies_and_vacancies_count()
db.close()