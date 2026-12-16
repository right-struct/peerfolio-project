CSS 225  /  WEB PROGRAMMING FUNDAMENTALS Student Portfolio Feedback 

## **Техническое задание и архитектура** 

Peerfolio — рабочее название • Тема №23 • Команда из 4 студентов • Версия 0.1 

Статус: проект документа для согласования. Обязательные требования взяты из Final Project Topics and Work Plans (CSS 225), стр. 1–2, 6, 8–11. Конкретные технические решения ниже предлагаются команде и не являются утверждёнными требованиями преподавателя. 

# **1. Цель и границы проекта** 

Создать веб-платформу, где студенты публикуют ссылки на свои работы, получают обратную связь от других студентов и отмечают учтённые замечания. Основная сущность — проект, основной бизнеспроцесс — получение и обработка feedback. 

|**Обязательный функционал**|**Вне обязательного объёма**|
|---|---|
|**Регистрация, вход, выход; JWT**|Социальный вход, email-уведомления|
|**Полный CRUD проектов с публичным URL**|Хостинг проектов, загрузка файлов|
|**Добавление, изменение и удаление своих**|Чат, лайки, рейтинги|
|**комментариев**||
|**Владелец отмечает feedback как Addressed**|AI reviews, предпросмотр URL, проверка плагиата|



# **2. Пользовательские сценарии** 

S1. Студент регистрируется, входит, создаёт проект с названием, описанием и URL, затем редактирует или удаляет его в My Projects. 

S2. Другой студент открывает Explore, выбирает проект, переходит по ссылке и оставляет комментарий. Он может изменить или удалить только свой комментарий. 

S3. Владелец читает feedback, исправляет работу и нажимает Mark as Addressed. Статус сохраняется в базе и виден после перезагрузки. 

PEERFOLIO  •  v0.1  /  На согласование                                      1 

CSS 225  /  WEB PROGRAMMING FUNDAMENTALS 

# **3. Архитектура и технологии** 

Трёхуровневая архитектура: Browser → HTTP/JSON → FastAPI → SQLAlchemy → PostgreSQL. Ответ проходит обратно до обновления DOM. Прямого доступа браузера к БД нет. 

|**Уровень**|**Технологии и ответственность**|
|---|---|
|**Frontend**|HTML, CSS, vanilla JavaScript; Fetch API,<br>async/await; адаптивность и доступность.|
|**Backend**|Python, FastAPI; routers, schemas, models, services;<br>Pydantic v2.|
|**Database**|PostgreSQL, SQLAlchemy 2.x, Alembic migrations.|
|**Security**|JWT, Argon2, проверки владельца на сервере.|
|**QA / Git**|Pytest, отдельная PostgreSQL test DB; GitLab,<br>branches, merge requests.|



## **Структура репозитория** 

frontend/ — index.html, login.html, register.html, my-projects.html, project.html, project-form.html; css/ (style, components, responsive); js/ (api, auth, projects, feedback, ui); assets/. 

backend/ — app/main.py, database.py, config.py; models/, schemas/, routers/, services/, core/; alembic/, tests/, requirements.txt, alembic.ini. 

docs/ — ERD, API.md; корень — README.md, .env.example, .gitignore. 

## **Поток запроса** 

1. Пользователь отправляет форму. 2. JS валидирует ввод и вызывает fetch. 3. FastAPI проверяет JWT и Pydantic-схему. 4. Service проверяет права и выполняет транзакцию. 5. PostgreSQL сохраняет данные. 6. API возвращает JSON и HTTP status. 7. UI показывает результат или ошибку. 

Предлагается обслуживать frontend и API с одного origin через FastAPI; при раздельном запуске согласовать адрес API и ограниченный CORS. Секреты хранить только в окружении backend. 

PEERFOLIO  •  v0.1  /  На согласование                                      2 

### CSS 225  /  WEB PROGRAMMING FUNDAMENTALS 

# **4. Модель данных (ERD)** 

USERS (1) → (N) PROJECTS; USERS (1) → (N) FEEDBACK; PROJECTS (1) → (N) FEEDBACK. PK — первичный ключ; FK — внешний ключ. 

|**Таблица / поле**|**Тип и ограничения**|
|---|---|
|**users.id**|integer, PK|
|**name / email**|varchar(100) / varchar(254), NOT NULL; email<br>UNIQUE|
|**password_hash / created_at**|text NOT NULL / timestamptz|
|**projects.id / owner_id**|integer PK / FK users.id, NOT NULL|
|**title / description**|varchar(120) / text; обязательные|
|**project_url / category**|text / varchar(50); HTTP(S), категория по<br>согласованному списку|
|**created_at / updated_at**|timestamptz|
|**feedback.id / project_id**|integer PK / FK projects.id, NOT NULL|
|**author_id / content**|FK users.id / text NOT NULL|
|**is_addressed**|boolean NOT NULL DEFAULT false|
|**created_at / updated_at**|timestamptz|



## **Правила целостности и доступа** 

Владелец проекта определяется по JWT. Автор комментария определяется аналогично. Удаление проекта каскадно удаляет его feedback (предлагаемое правило). Индексы на owner_id, project_id и author_id. Пароли в открытом виде не хранятся. 

Предлагаемые лимиты: title 3–120, description 10–2000, content 1–1000 символов; URL до 2048 символов. Обрезать пробелы, проверять пустые значения. URL не загружать и не проверять сетевым запросом. 

Предлагается: все авторизованные пользователи могут просматривать проекты; комментарии к своему проекту разрешены; Addressed — односторонний переход false → true. Изменение текста комментария не меняет статус автоматически. Эти решения требуют утверждения. 

PEERFOLIO  •  v0.1  /  На согласование                                      3 

### CSS 225  /  WEB PROGRAMMING FUNDAMENTALS 

# **5. API Contract** 

Базовый путь /api. Формат JSON; защищённые запросы: Authorization: Bearer <token>. Все маршруты ниже, кроме регистрации и входа, требуют JWT. /projects/my объявить до /projects/{id}. 

|**Метод и маршрут**|**Действие / успешный код**|
|---|---|
|**POST /auth/register**|Создать пользователя • 201|
|**POST /auth/login**|Получить JWT • 200|
|**GET /auth/me**|Текущий пользователь • 200|
|**GET /projects**|Список проектов • 200|
|**GET /projects/my**|Свои проекты • 200|
|**GET /projects/{id}**|Детали • 200|
|**POST /projects**|Создать • 201|
|**PATCH /projects/{id}**|Изменить свой • 200|
|**DELETE /projects/{id}**|Удалить свой • 204|
|**GET /projects/{id}/feedback**|Список feedback • 200|
|**POST /projects/{id}/feedback**|Добавить • 201|
|**PATCH /feedback/{id}**|Изменить свой текст • 200|
|**DELETE /feedback/{id}**|Удалить свой • 204|
|**PATCH /feedback/{id}/addressed**|Владелец отмечает • 200|



Ошибки: 401 — отсутствующий/недействительный JWT; 403 — недостаточно прав; 404 — запись не найдена; 409 — email уже занят; 422 — невалидный ввод. Ошибка: {"detail": "message"} либо стандартный массив ошибок Pydantic. Frontend проверяет response.ok; при 204 не читает JSON. 

## **Форматы данных (предлагаемые)** 

Register: {name, email, password}; Login: {email, password}; ответ Login: {access_token, token_type: "bearer"}; Me/Register: {id, name, email}. 

Project create/update: {title, description, project_url, category}; ответ: те же поля + id, owner_id, author_name, feedback_count, created_at, updated_at. Списки — массивы объектов. 

Feedback create/update: {content}; ответ: {id, project_id, author_id, author_name, content, is_addressed, created_at, updated_at}. Addressed: без тела, ответ — обновлённый feedback. 

PEERFOLIO  •  v0.1  /  На согласование                                      4 

CSS 225  /  WEB PROGRAMMING FUNDAMENTALS 

# **6. Frontend: страницы и требования** 

|**Страница**|**Функции и компоненты**|
|---|---|
|**login.html / register.html**|Формы, labels, ошибки полей, переход между<br>входом и регистрацией.|
|**index.html — Explore**|Карточки проектов, автор, категория, число<br>комментариев; поиск и фильтр (предлагаются).|
|**my-projects.html**|Свои проекты; New, Edit, Delete; подтверждение<br>удаления.|
|**project-form.html**|Общая форма создания/редактирования;<br>заполнение данных при edit; Cancel, Save.|
|**project.html**|Детали, безопасная внешняя ссылка, список<br>feedback, форма комментария; действия по<br>правам.|



## **UI и интеграция** 

Рабочий дизайн: английский интерфейс, Inter или системный шрифт, светлый фон #F8FAFC, основной #7C3AED, тёмный текст #1E1B4B. Open и Addressed различаются текстом, а не только цветом. Адаптивная сетка, видимый keyboard focus, семантический HTML, подписи полей. 

api.js — общий fetch wrapper; auth.js — login/register/logout, текущий пользователь; projects.js — CRUD; feedback.js — комментарии и статус; ui.js — состояния, сообщения, диалоги. Для каждой загрузки: loading, success, empty, error; при отправке блокировать повторный submit. 

Кнопки Edit/Delete проекта видит владелец; Edit/Delete комментария — автор; Mark as Addressed — владелец проекта при открытом статусе. Скрытие кнопок не заменяет backend-проверки. 

Предлагается хранить короткоживущий JWT в sessionStorage, очищать при logout и 401; не хранить там проекты или комментарии. Не вставлять пользовательский текст через innerHTML: использовать textContent. Внешние ссылки только HTTP(S), rel="noopener noreferrer". 

PEERFOLIO  •  v0.1  /  На согласование                                      5 

CSS 225  /  WEB PROGRAMMING FUNDAMENTALS 

# **7. Команда и план реализации** 

|**Роль**|**Зона ответственности**|
|---|---|
|**Student 1 — Database**|ERD, ORM, миграции, constraints, DB tests.|
|**Student 2 — Backend**|Auth, CRUD, feedback, permissions, API tests.|
|**Student 3 — Frontend (твоя роль)**|Wireframes, HTML/CSS, формы, DOM,<br>адаптивность, accessibility.|
|**Student 4 — Integration**|Fetch, auth integration, UI states, интеграционные<br>проверки, README.|



Каждый участник пишет код, делает meaningful commits, проверяет работу другого участника и понимает полный request–response flow. Ветки feature/database, feature/backend, feature/frontend, feature/integration; объединение через merge requests. 

|**День**|**Результат**|
|---|---|
|**1**|Утвердить scope, сценарии, роли, wireframes, task<br>board.|
|**2**|ERD, schemas, API contract, migrations, skeleton.|
|**3**|Регистрация, login, JWT; формы frontend.|
|**4**|CRUD проектов, ownership; проверка /docs.|
|**5**|Подключить GET/POST, реальные данные в<br>браузере.|
|**6**|Update/delete, feedback и Addressed.|
|**7**|Validation, UI states, responsive, security.|
|**8**|Автоматические и ручные тесты, исправления.|
|**9–10**|README, demo data, презентация, репетиция<br>защиты.|



Интеграцию начинать до дня 8. Точные сроки сдачи и слот защиты объявляет преподаватель; 

календарные даты не предполагаются. 

PEERFOLIO  •  v0.1  /  На согласование                                      6 

CSS 225  /  WEB PROGRAMMING FUNDAMENTALS 

# **8. Тестирование и критерии приёмки** 

Минимум 6 автоматических backend-тестов на отдельной PostgreSQL test database. Предлагаемый набор расширяет обязательный минимум: 

- Регистрация и вход успешны (два отдельных теста). 

- Запрос без JWT отклоняется (401). 

- Создание проекта успешно, запись сохранена. 

- Другой пользователь не может изменить проект (403). 

- Невалидный URL или пустой title отклоняется (422). 

- Автор создаёт, изменяет и удаляет свой feedback; чужой edit/delete отклоняется. 

- Только владелец проекта может отметить feedback Addressed; повторный запрос безопасен. 

- Удаление проекта не оставляет зависимых комментариев. 

Ручная проверка: два аккаунта, полный CRUD через браузер, сохранение после reload и рестарта backend, успешные и запрещённые действия, ошибки сети, пустые списки, мобильная версия и клавиатурная навигация. 

# **9. Сдача и защита** 

Moodle: доступная экзаменаторам ссылка GitLab, архив той же версии, README с запуском и тестами, ERD, миграции, тесты, таблица вклада, AI-use statement, презентация PPTX/PDF; deployment link при наличии. 

Защита 15 минут: 0–2 архитектура; 2–7 live demo; 7–13 индивидуальные вопросы; 13–15 дополнительные вопросы. Оценка: frontend 6, API/integration 8, DB 6, auth 8, testing 4, individual defence 8 (всего 40). 

# **10. Решения для утверждения** 

Команда должна подтвердить название, язык и дизайн, поля и лимиты, доступ к просмотру, selffeedback, переход Addressed, каскадное удаление, JSON и HTTP-коды, хранение JWT, способ запуска, роли и сроки. После согласования зафиксировать версию 1.0 в docs/ и обновлять контракт через merge requests. 

PEERFOLIO  •  v0.1  /  На согласование                                      7 

