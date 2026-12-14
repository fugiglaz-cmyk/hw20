# Personal Finance Tracker

Консольний застосунок для обліку особистих фінансів на Python 3.11+ та SQLite.
Сторонні бібліотеки не потрібні.

## Запуск

1. Переконайтеся, що встановлено Python 3.11 або новіший.
2. Відкрийте термінал у цій директорії.
3. Виконайте:

```bash
python main.py
```

Під час першого запуску автоматично створиться файл `finance.db`, таблиці
та початкові категорії і рахунок.

## Структура

- `main.py` — консольне меню та взаємодія з користувачем.
- `database.py` — підключення, створення таблиць та початкові дані.
- `finance_service.py` — CRUD-операції, фільтри та аналітичні SQL-запити.
- `validators.py` — перевірка суми, дати та тексту.
- `finance.db` — база SQLite (створюється автоматично).

## Структура БД

- `accounts`: id, name, initial_balance, currency, created_at.
- `categories`: id, name, type (`income` або `expense`).
- `transactions`: id, account_id, category_id, amount, description,
  transaction_date, created_at.

Початковий баланс рахунку не може бути від'ємним; сума транзакції має бути
додатною. Тип категорії обмежений значеннями `income` та `expense`.
Зовнішні ключі та `ON DELETE RESTRICT` захищають цілісність даних.

## Реалізовані SQL-конструкції

`SELECT`, `INSERT`, `UPDATE`, `DELETE`, `WHERE`, `ORDER BY`, `GROUP BY`,
`HAVING`, `INNER JOIN`, `LEFT JOIN`, `SUM`, `COUNT`, `COALESCE`.

Запити параметризовані. Операції запису виконуються в транзакціях SQLite
через контекстний менеджер з автоматичним commit/rollback.
