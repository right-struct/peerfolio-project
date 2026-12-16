# Final Project Work Plan

CSS 225 Web Programming Fundamentals 

Develop the topic assigned by the teaching team. This handbook defines the practical scope for 1 from all 27 topics and the common requirements for submission and defence. Complete your assigned topic only, not all topics. 

**Working period** 9–10 days. Team size: four students. Final: project and defence only, 40 points. Defence: 15 minutes per team, including setup and questions. 

## **Common technical requirements** 

| **Area**      | **Requirement**                                                                                                                                |
| ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Frontend      | HTML, CSS, vanilla JavaScript; responsive interface; Fetch API and async/await.                                                                |
| Backend       | Python and FastAPI; separate routers, schemas, models and services; Pydantic v2 validation.                                                    |
| Database      | PostgreSQL, SQLAlchemy 2.x and Alembic migrations.                                                                                             |
| Security      | Registration, login, JWT verification, frontend logout, Argon2 hashing and backend ownership/role checks.                                      |
| Functionality | Full CRUD for the main resource, plus the assigned business workflow. Supporting tables need only the operations required by that<br>workflow. |
| Quality       | Loading, success, empty and error states; at least six automated backend tests; a separate PostgreSQL test database.                           |
| Collaboration | Shared GitLab repository, meaningful commits, branches and merge requests.                                                                     |
| Documentation | README, ER diagram, setup and test instructions, migrations, contribution table and AI-use statement.                                          |



Suggested database size: 3–5 tables including users. Add a small association table only where needed. Topic table names below are suggestions, not an exact required schema. 

1 

## **Scope security and verification** 

The frontend must display real data from PostgreSQL through FastAPI. Hardcoded lists or browser storage do not replace the database. Confirmed operations must update data consistently, including capacity, availability and duplicate checks. 

- Enforce authentication and authorization on the backend. Never trust a user ID or role supplied by the frontend as proof of permission. 

- Store password hashes only. Keep real database credentials and JWT secrets out of Git and frontend code. Provide .env.example with placeholders. 

- Check HTTP response status. Show useful validation and failed-request messages without exposing internal stack traces. 

- Display untrusted text safely. Use prepared demonstration data rather than sensitive personal information. 

- For shared limits, use database constraints or suitable transactions so concurrent requests cannot exceed capacity or allocate the same item twice. 

### **Not required** 

Payments, live chat, maps, SMS, email delivery, file uploads, external APIs, machine learning and paid AI services are not required. Use prepared local images if needed. Deployment is recommended; a working local application is acceptable unless separately required. 

### **Minimum automated tests** 

- Successful registration. 

- Successful login. 

- Protected request rejected without valid authentication. 

- Successful creation of the main resource. 

- Another user’s unauthorized modification rejected. 

- Invalid input or a topic-specific rule violation rejected. 

Also manually test full browser CRUD, persistence after reload and backend restart, and the successful and rejected paths of the business workflow. AI tools are allowed, but every member must understand, test and explain submitted code. Do not share secrets or private data with AI services. 

2 

## **Assigned topic specification** 

| **No and topic**                                | **Required functionality**                                                                                            | **Scope and business rules**                                                                                                               | **Suggested tables**          | **Not required**                                                                      | **Implementation order**                                                                                     |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------- | ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| **23 Student**<br>**Portfolio**<br>**Feedback** | Project-entry CRUD with a<br>public URL, comments,<br>comment-author editing and<br>owner-marked addressed<br>status. | Users edit/delete only their<br>comments. Only project owners<br>mark feedback addressed. Do<br>not automatically fetch<br>submitted URLs. | users, projects,<br>feedback. | Hosting, code<br>execution,<br>previews,<br>plagiarism<br>detection or AI<br>reviews. | Build projects; add feedback;<br>enforce ownership and<br>statuses; connect pages; test<br>cross-user edits. |

 

## **Work plan for 9 to 10 days** 

|**Day**|**Activity and expected result**|
|---|---|
|1|Agree on scope, three user scenarios, business rules and responsibilities. Prepare sketches and a task board.|
|2|Design ERD, ORM models, Pydantic schemas, endpoints and migrations. Produce a working skeleton.|
|3|Implement registration, login and authentication dependencies. Verify protected requests.|
|4|Implement main-resource CRUD and ownership checks. Test endpoints in /docs.|
|5|Build frontend pages and connect GET/POST. Display and create real records.|
|6|Connect update/delete and implement the assigned business workflow.|
|7|Add validation, UI states, responsive styling and permission checks.|
|8|Run automated and manual tests; fix integration and security defects.|
|9|Finish README, demonstration data, slides and submission.|
|10 if available|Rehearse the 15-minute defence and resolve remaining issues.|



Integrate throughout the project. Do not wait until Day 8 to connect the frontend and backend. 

### **Suggested division of work** 

|**Member**|**Primary responsibility**|
|---|---|
|Student 1|Database models, relationships, migrations, ERD and database tests.|
|Student 2|Backend CRUD, business rules, ownership checks and API tests.|
|Student 3|Frontend pages, forms, responsive styling and accessibility.|
|Student 4|Frontend API/authentication integration, UI states, integration checks and README coordination.|



These are primary responsibilities, not isolated roles. Every member must contribute code, review another member’s work and understand the complete request–response flow. 


## **Submission and acceptance checklist** 

### **Before submission verify that** 

- A new user can register and log in; protected requests reject invalid authentication. 

- The frontend displays PostgreSQL data through FastAPI. 

- Main-resource CRUD works; changes survive reload and backend restart. 

- Users cannot modify another user’s protected records. 

- The business workflow accepts valid actions and rejects invalid actions. 

- Validation, loading, empty and failed-request states are visible. 

- Automated tests run against a separate PostgreSQL database. 

- No real secrets are committed to Git. 

- Another person can start the project using the README. 

- Every member can explain their contribution. 

### **Submit through Moodle** 

- GitLab repository link accessible to examiners. 

- Source-code archive matching the submitted repository version. 

- README, ER diagram, migrations and tests. 

- Contribution table and brief statement of significant AI assistance. 

- Defence presentation in PowerPoint or PDF. 

- Deployed application links, if available. 

The submission deadline and individual team slots will be announced by the teaching team. 


## **Defence and assessment** 

The examination runs from 09:00 to 17:00 with a break from 13:00 to 14:00. Attend your assigned team slot. Each team has 15 minutes in total, including setup and transition. 

|**Time**|**Activity**|
|---|---|
|0–2 minutes|Topic,problem, intended users and architecture.|
|2–7 minutes|Live application demonstration.|
|7–13 minutes|Individual explanations andquestions for all four students.|
|13–15 minutes|Additionalquestions and transition.|



### **Prepare the live demonstration** 

Open the application, repository and slides before your slot. Prepare at least two user accounts and sufficient data. Show login, real PostgreSQL data, CRUD, persistence, the topic-specific workflow and a rejected unauthorized or invalid action. Slides do not replace a working application. All four members must speak. 

### **Assessment** 

|**Criterion**|**Points**|
|---|---|
|Frontend and accessibility|6|
|FastAPI and frontend–backend integration|8|
|PostgreSQL andpersistent data|6|
|Authentication and authorization|8|
|Reliability, testingand reproducibility|4|
|Individual explanation and defence|8|
|Total|40|



The shared application is assessed out of 32 points. Each student receives an individual defence score out of 8 points. Team members may receive different marks. Extra features do not replace required functionality. 

Be ready to trace a browser action through the HTTP request, FastAPI validation, business logic, database operation, response and DOM update. Explain ownership checks and one real problem you investigated and fixed. 

