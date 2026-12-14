"""Console interface for Personal Finance Tracker."""
from datetime import date
import sqlite3

from database import initialize_database
from finance_service import FinanceService


service = FinanceService()


def print_categories():
    categories = service.list_categories()
    for item in categories:
        print(f'{item["id"]}. {item["name"]} ({item["type"]})')


def print_accounts():
    accounts = service.list_accounts()
    for item in accounts:
        print(f'{item["id"]}. {item["name"]} [{item["currency"]}]')


def show_transactions(rows):
    if not rows:
        print("Транзакцій не знайдено.")
        return
    for row in rows:
        sign = "+" if row["type"] == "income" else "-"
        print(
            f'ID {row["id"]} | {row["transaction_date"]} | '
            f'{row["category"]} | {sign}{row["amount"]:.2f} | '
            f'{row["account"]} | {row["description"]}'
        )


def add_transaction():
    print("\nРахунки:")
    print_accounts()
    account_id = int(input("ID рахунку: "))
    print("\nКатегорії:")
    print_categories()
    category_id = int(input("ID категорії: "))
    amount = input("Сума: ")
    description = input("Опис: ")
    transaction_date = input(
        f"Дата (РРРР-ММ-ДД, Enter = {date.today()}): "
    ).strip() or date.today().isoformat()
    service.add_transaction(
        account_id, category_id, amount, description, transaction_date
    )
    print("Транзакцію додано.")


def edit_transaction():
    transaction_id = int(input("ID транзакції для редагування: "))
    print_categories()
    category_id = int(input("Новий ID категорії: "))
    print_accounts()
    account_id = int(input("ID рахунку: "))
    amount = input("Нова сума: ")
    description = input("Новий опис: ")
    transaction_date = input("Нова дата (РРРР-ММ-ДД): ")
    service.update_transaction(
        transaction_id, account_id, category_id, amount,
        description, transaction_date
    )
    print("Транзакцію оновлено.")


def filter_transactions():
    category_raw = input("ID категорії (Enter — усі): ").strip()
    date_from = input("Дата від (Enter — без обмеження): ").strip() or None
    date_to = input("Дата до (Enter — без обмеження): ").strip() or None
    rows = service.get_transactions(
        int(category_raw) if category_raw else None, date_from, date_to
    )
    show_transactions(rows)


def show_analytics():
    totals = service.totals()
    print(f'Доходи:  {totals["income"]:.2f} UAH')
    print(f'Витрати: {totals["expenses"]:.2f} UAH')
    print(f'Баланс:  {totals["balance"]:.2f} UAH')
    print("\nВитрати за категоріями:")
    for row in service.expenses_by_category():
        print(f'  {row["name"]}: {row["total_expenses"]:.2f}')
    print("\nКількість транзакцій за категоріями:")
    for row in service.transaction_counts():
        print(f'  {row["name"]}: {row["transactions_count"]}')


def main():
    initialize_database()
    actions = {
        "1": ("Додати дохід/витрату", add_transaction),
        "2": ("Показати всі транзакції", lambda: show_transactions(
            service.get_transactions()
        )),
        "3": ("Редагувати транзакцію", edit_transaction),
        "4": ("Видалити транзакцію", lambda: service.delete_transaction(
            int(input("ID транзакції: "))
        )),
        "5": ("Фільтр транзакцій", filter_transactions),
        "6": ("Фінансова статистика", show_analytics),
        "7": ("Показати категорії", print_categories),
        "8": ("Додати категорію", lambda: service.add_category(
            input("Назва: "), input("Тип (income/expense): ").strip().lower()
        )),
    }
    while True:
        print("\n=== PERSONAL FINANCE TRACKER ===")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Вихід")
        choice = input("Ваш вибір: ").strip()
        if choice == "0":
            print("До побачення!")
            break
        action = actions.get(choice)
        if action is None:
            print("Невірний пункт меню.")
            continue
        try:
            action[1]()
        except (ValueError, sqlite3.Error) as error:
            print(f"Помилка: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nРоботу перервано.")
            break


if __name__ == "__main__":
    man()
