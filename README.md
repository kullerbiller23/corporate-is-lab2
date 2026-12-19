# Corporate IS — Lab 1

Лабораторная работа №1: **Git, Docker, Django, PostgreSQL — первое приложение**.

Учебная мини-информационная система для учёта сотрудников отдела продаж: интерфейс — стандартная административная панель Django, данные хранятся в PostgreSQL, запущенном в Docker.

## Стек

- Python 3.15.2
- Django 6.1.4
- PostgreSQL 16 (`postgres:16` в Docker)
- Docker Compose
- `psycopg2-binary` 2.9.13 — драйвер PostgreSQL для Python
- `python-dotenv` 1.2.4 — загрузка переменных окружения из `.env`
- Git и GitHub

## Что реализовано

- Django-проект `config` и приложение `employees`.
- Модель `Employee` с полями трёх типов: `full_name` (`CharField`), `position` (`CharField`), `hired_at` (`DateField`).
- Модель зарегистрирована в admin panel; в списке сотрудников отображаются ФИО, должность и дата приёма, работает поиск по ФИО и должности.
- PostgreSQL 16 описан в `docker-compose.yml` (сервис `db`, том `pgdata` для хранения данных).
- Django подключён к PostgreSQL через переменные окружения из `.env`; `.env` добавлен в `.gitignore` и не хранится в репозитории.
- В локальной базе созданы три записи о сотрудниках, добавленные через форму административной панели.
- Версии зависимостей зафиксированы в `requirements.txt`.

## Структура проекта

```text
corporate-is-lab1/
├── config/                  # настройки и корневой URLconf Django-проекта
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── __init__.py
├── employees/               # первое приложение
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── admin.py             # регистрация Employee в admin panel
│   ├── apps.py
│   ├── models.py            # модель Employee
│   └── ...
├── .env.example             # образец переменных окружения (коммитится)
├── .gitignore
├── docker-compose.yml       # сервис PostgreSQL
├── manage.py
├── README.md
└── requirements.txt
```

## Требования для запуска

- Git;
- Docker Desktop с запущенным Docker Engine и Docker Compose v2;
- Python 3.12–3.15 (проект проверен на Python 3.15.2 и Django 6.1.4).

## Запуск

Команды ниже приведены для Windows PowerShell. В Linux/macOS используйте `python3` и `source venv/bin/activate`.

### 1. Клонировать репозиторий

```powershell
git clone https://github.com/kullerbiller23/corporate-is-lab1.git
cd corporate-is-lab1
```

### 2. Создать виртуальное окружение и установить зависимости

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Если PowerShell не разрешает запуск `Activate.ps1`, активация не обязательна — можно вызывать Python окружения напрямую:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Создать файл с настройками подключения

```powershell
Copy-Item .env.example .env
```

В Linux/macOS: `cp .env.example .env`.

Файл `.env` содержит:

| Переменная | Значение | Назначение |
|---|---|---|
| `POSTGRES_DB` | `corporate_is` | имя базы данных |
| `POSTGRES_USER` | `corporate_is` | пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | `corporate_is_password` | пароль (только для локальной учебной среды) |
| `POSTGRES_HOST` | `localhost` | адрес БД: Django запущен на хосте, PostgreSQL — в Docker |
| `POSTGRES_PORT` | `5432` | проброшенный порт PostgreSQL |

Эти значения совпадают с переменными сервиса `db` в `docker-compose.yml`. Файл `.env` в репозиторий не попадает.

### 4. Поднять PostgreSQL

```powershell
docker compose up -d
docker compose ps
```

Проверить, что база отвечает:

```powershell
docker compose exec db pg_isready -U corporate_is -d corporate_is
```

Первая команда также скачает образ `postgres:16`, если его ещё нет локально. Данные сохраняются в именованном Docker-томе `pgdata`, поэтому переживают остановку и пересоздание контейнера.

### 5. Применить миграции и создать администратора

```powershell
python manage.py migrate
python manage.py createsuperuser
```

Команда `createsuperuser` интерактивно запросит логин, e-mail и пароль. Эти данные в репозитории не хранятся. Если виртуальное окружение не активировано, используйте `.\venv\Scripts\python.exe` вместо `python`.

### 6. Запустить сервер разработки

```powershell
python manage.py runserver
```

Открыть в браузере:

- <http://127.0.0.1:8000/> — стартовая страница Django;
- <http://127.0.0.1:8000/admin/> — административная панель.

В админке в разделе **Сотрудники** можно просматривать, добавлять и редактировать записи `Employee`.

### 7. Проверить данные в PostgreSQL

```powershell
docker compose exec db psql -U corporate_is -d corporate_is -c "SELECT * FROM employees_employee;"
docker compose exec db psql -U corporate_is -d corporate_is -c "\dt"
```

После миграций в локальной базе должно быть три записи: Смирнова Анна Ивановна, Козлов Дмитрий Сергеевич и Орлова Елена Павловна. Они были добавлены через форму admin panel и хранятся в локальном Docker-томе (в Git данные БД не коммитятся).

### Остановка

```powershell
docker compose down
```

Команда останавливает и удаляет контейнер, но сохраняет данные в томе `pgdata`. Полностью удалить локальную базу, включая сотрудников и суперпользователя:

```powershell
docker compose down -v
```

После этого для чистой базы снова выполните `python manage.py migrate` и `python manage.py createsuperuser`.

## Модель данных

```python
class Employee(models.Model):
    full_name = models.CharField(max_length=200)
    position = models.CharField(max_length=100)
    hired_at = models.DateField()
```

| Поле | Тип Django | Смысл |
|---|---|---|
| `full_name` | `CharField(max_length=200)` | ФИО сотрудника |
| `position` | `CharField(max_length=100)` | должность |
| `hired_at` | `DateField` | дата приёма на работу |

## Черновая идея мини-ИС для итогового проекта

**CRM отдела продаж.** Система должна помогать вести клиентов, сделки и работу менеджеров, а руководителю — видеть состояние продаж.

- **Клиенты:** название компании, ИНН, контактное лицо, телефон, e-mail.
- **Сотрудники:** уже есть модель `Employee`; сотрудник может быть менеджером или руководителем.
- **Сделки:** клиент, ответственный менеджер, продукт или услуга, сумма, этап воронки продаж, дата создания и закрытия.
- **Взаимодействия и задачи:** клиент, ответственный сотрудник, срок, статус, комментарий о звонке или встрече.
- **Продукты и услуги:** название, цена, описание.

Основные связи: клиент — много сделок; сотрудник — много сделок; сделка — много взаимодействий. Роли: администратор, руководитель отдела продаж, менеджер. На следующих этапах можно добавить фильтры и отчёты по выручке, REST API на Django REST Framework и отдельный интерфейс на React.
