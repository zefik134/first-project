# Order Tracker API

REST API сервис для отслеживания и управления заказами доставки с ролевой моделью доступа и аутентификацией на базе JWT (HttpOnly cookies).

## Стек технологий

* **Backend:** Python 3.11+, FastAPI
* **База данных и ORM:** PostgreSQL, SQLAlchemy 2.0, Alembic (миграции)
* **Валидация и безопасность:** Pydantic, PyJWT, pwdlib (хэширование паролей)
* **Инфраструктура:** Docker, Docker Compose

## Основной функционал

* **Аутентификация и авторизация:** регистрация, вход и выход из системы с хранением JWT-токена в защищённых `HttpOnly` куках.
* **Ролевая модель доступа:**
  * `default_user` — создание заказов, отмена своих новых заказов, просмотр и редактирование профиля.
  * `courier` — принятие свободных заказов в работу и их завершение.
  * `superadmin` — управление ролями пользователей и полный доступ к заказам.
* **Защита от состояния гонки (Race Condition):** атомарное изменение статусов заказов на уровне базы данных через `UPDATE ... RETURNING`.
* **Пагинация:** постраничный вывод списков пользователей и заказов (`limit` / `offset`).

## Основные эндпоинты

### Пользователи (`/users`)
* `POST /users/register` — регистрация нового пользователя
* `POST /users/login` — вход в систему и установка JWT в cookie
* `DELETE /users/logout` — выход из системы (очистка cookie)
* `GET /users/get_all` — получение списка пользователей с пагинацией
* `PATCH /users/patch_data_user` — обновление данных текущего пользователя
* `PATCH /users/password` — смена пароля
* `PATCH /users/patch_role_user/{email}` — изменение роли пользователя (только для `superadmin`)

### Заказы (`/orders`)
* `GET /orders` — получение списка заказов с пагинацией
* `POST /orders/create_order` — создание нового заказа (для `default_user`)
* `PATCH /orders/take_order/{id}` — взять заказ в доставку (перевод в статус `DELIVERING`)
* `PATCH /orders/finish_order/{id}` — завершить доставку (перевод в статус `DELIVERED`)
* `PATCH /orders/canceled_orders/{id}` — отменить свой заказ (если он в статусе `NEW`)

## Локальный запуск

1. **Клонируйте репозиторий:**
   ```bash
   git clone https://github.com
   cd first-project
   ```

2. **Создайте и активируйте виртуальное окружение:**
   ```bash
   python -m venv .venv
   # Для Windows:
   .venv\Scripts\activate
   # Для Linux/macOS:
   source .venv/bin/activate
   ```

3. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Настройте переменные окружения:**
   Создайте файл `.env` в корне проекта (по примеру `.env.example`) и укажите свои параметры:
   ```env
   DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/dbname
   SECRET_KEY=your_secret_key
   ALGORITHM=HS256
   SUPERADMIN=admin@example.com
   ```

5. **Примените миграции базы данных:**
   ```bash
   alembic upgrade head
   ```

6. **Запустите сервер:**
   ```bash
   uvicorn main:app --reload
   ```

После запуска интерактивная документация Swagger UI будет доступна по адресу: `http://127.0.0`