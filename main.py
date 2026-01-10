from src.db_manager import DBManager


def main():
    with DBManager() as db_manager:
        while True:
            print("\n---- Добро пожаловать в систему управления вакансиями ----")
            print("Пожалуйста, выберите действие:")
            print("1. Получить список компаний и количество вакансий у каждой компании")
            print("2. Получить зарплату для каждой вакансии")
            print("3. Получить среднюю зарплату для указанной вакансии")
            print("4. Получить вакансии с зарплатой выше средней по всем вакансиям")
            print("5. Найти вакансии по ключевому слову")
            print("6. Выход")

            choice = input("Введите номер действия (1-6): ")

            if choice == "1":
                companies = db_manager.get_companies_and_vacancies_count()
                print("\n--- Список компаний и количество вакансий ---")
                for company in companies:
                    print(f"Компания: {company['name']}, Вакансий: {company['vacancies_count']}")

            elif choice == "2":
                salaries = db_manager.get_salary_for_each_vacancy()
                print("\n--- Зарплата для каждой вакансии ---")
                for salary_info in salaries:
                    print(
                        f"Вакансия: {salary_info['vacancy_name']}, Средняя зарплата: {salary_info['average_salary']}, "
                        f"Работодатель: {salary_info['employer_name']}"
                    )

            elif choice == "3":
                vacancy_name = input("Введите название вакансии: ")
                avg_salary_info = db_manager.get_avg_salary_by_vacancy_name(vacancy_name)
                print(
                    f"Вакансия: {avg_salary_info['vacancy_name']}, Средняя зарплата: {avg_salary_info['average_salary']}"
                )

            elif choice == "4":
                higher_salary_vacancies = db_manager.get_vacancies_with_higher_salary()
                print("\n--- Вакансии с зарплатой выше средней ---")
                if higher_salary_vacancies:
                    for vacancy in higher_salary_vacancies:
                        print(
                            f"Вакансия: {vacancy['vacancy_name']}, Зарплата от: {vacancy['salary_from']}, до: {vacancy['salary_to']}"
                        )
                else:
                    print("Нет вакансий с зарплатой выше средней.")

            elif choice == "5":
                keyword = input("Введите ключевое слово для поиска вакансий: ")
                matched_vacancies = db_manager.get_vacancies_with_keyword(keyword)
                print("\n--- Найденные вакансии ---")
                if matched_vacancies:
                    for vacancy in matched_vacancies:
                        print(
                            f"Вакансия: {vacancy['vacancy_name']}, Зарплата от: {vacancy['salary_from']}, до: {vacancy['salary_to']}"
                        )
                else:
                    print("Вакансий с указанным словом не найдено.")

            elif choice == "6":
                print("Выход из программы.")
                break

            else:
                print("Неверный ввод. Пожалуйста, попробуйте снова.")


if __name__ == "__main__":
    main()
