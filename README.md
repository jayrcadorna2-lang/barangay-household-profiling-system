# Barangay Household Profiling and Demographic Report System

### A Case Study for Barangay Libsong East, Lingayen, Pangasinan

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)

---

## Project Information

| Information | Details |
|---|---|
| Project Title | Barangay Household Profiling and Demographic Report System |
| Location | Barangay Libsong East, Lingayen, Pangasinan |
| Course and Section | IV-BSIT-A |
| Subject | ELEC 4 - Python Programming |
| Instructor | Carl Gustaf Patrick B. Ferrer |
| Date of Submission | December 2026 |

## Project Developers

- Absalon, Hero R.
- Cadorna, Jay-R R.
- Yapit, Marc Angelo F.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Background of the Study](#background-of-the-study)
- [Statement of the Problem](#statement-of-the-problem)
- [Project Objectives](#project-objectives)
- [System Features](#system-features)
- [User Roles](#user-roles)
- [Technologies Used](#technologies-used)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Database Management](#database-management)
- [System Testing](#system-testing)
- [Security and Data Privacy](#security-and-data-privacy)
- [Scope and Limitations](#scope-and-limitations)
- [System Screenshots](#system-screenshots)
- [Future Improvements](#future-improvements)
- [Conclusion](#conclusion)
- [References](#references)

---

## Project Overview

The Barangay Household Profiling and Demographic Report System is a
web-based application developed to assist Barangay Libsong East,
Lingayen, Pangasinan, in managing household and resident information
and preparing demographic reports.

The system provides a centralized digital platform that allows
authorized barangay personnel to register, manage, update, search,
and organize household and resident records.

It is developed using Python, Flask, SQLite, SQLAlchemy, HTML, CSS,
and Jinja2.

The application includes role-based access control, data validation,
demographic reporting, activity monitoring, and database backup
and restoration.

The system aims to improve the organization, accessibility,
accuracy, and processing of barangay household and resident information.

---

## Background of the Study

Barangays serve as the primary administrative units of local
government in the Philippines. They are responsible for maintaining
community records, providing essential services, and assisting
residents with administrative concerns.

Traditional record management methods, such as paper-based documents
and separate digital files, may result in difficulties involving:

- Slow retrieval of resident information.
- Duplicate household and resident records.
- Incomplete or inconsistent information.
- Time-consuming demographic report preparation.
- Unauthorized access to confidential information.
- Accidental loss of important records.

To address these challenges, the Barangay Household Profiling and
Demographic Report System was developed to provide a centralized
and organized information management platform.

---

## Statement of the Problem

The project seeks to address the following problems:

1. Difficulty in organizing household and resident records.
2. Inefficient retrieval and updating of resident information.
3. Duplicate, incomplete, and invalid records.
4. Limited search and filtering capabilities.
5. Time-consuming preparation of demographic reports.
6. Difficulty monitoring user activities.
7. Risk of accidental database loss.
8. Unauthorized access to confidential barangay information.

---

## Project Objectives

### General Objective

To develop a web-based Barangay Household Profiling and Demographic
Report System that assists Barangay Libsong East, Lingayen,
Pangasinan, in managing household and resident information and
generating demographic reports efficiently.

### Specific Objectives

1. Develop a secure login and authentication module.
2. Implement household registration and management.
3. Implement resident registration and management.
4. Reduce duplicate and invalid records through data validation.
5. Provide search and filtering functionality.
6. Generate demographic summaries and printable reports.
7. Implement activity logging for administrative monitoring.
8. Provide database backup and restoration functionality.
9. Implement role-based access control.
10. Evaluate the system through functional testing and user
    acceptance testing.

---

## System Features

### 1. Authentication and Authorization

- User login and logout.
- Password verification.
- Session management.
- Account status verification.
- Role-based access control.
- Restricted access to protected pages.

### 2. Dashboard

- Centralized system navigation.
- Household and resident summaries.
- Access to demographic information.
- Quick access to system modules.
- Role-based navigation.

### 3. User Management

- Add staff accounts.
- Edit staff account information.
- Deactivate staff accounts.
- Assign user roles.
- Manage account access permissions.

### 4. Household Management

- Register new households.
- View household information.
- Update household records.
- Manage household identification codes.
- Organize households according to Purok.
- Associate residents with their corresponding households.
- Search and filter household records.

### 5. Resident Management

- Register new residents.
- View resident information.
- Update resident records.
- Associate residents with household records.
- Calculate resident age.
- Categorize residents according to age groups.
- Search resident information.
- Filter resident records.

### 6. Data Validation

- Required field validation.
- Duplicate household code prevention.
- Duplicate record checking according to validation rules.
- Input format validation.
- Error messages for invalid submissions.
- Data consistency checking.

### 7. Search and Filtering

The system supports available search and filtering criteria,
including:

- Resident name.
- Household information.
- Purok.
- Age group.

### 8. Demographic Reports

- Total household population summaries.
- Total registered residents.
- Population distribution.
- Age group summaries.
- Sex distribution.
- Demographic information organized by Purok.
- Printable demographic reports.
- Report preview and printing.

### 9. Activity Logs

- Record selected user activities.
- Monitor record creation.
- Monitor record modifications.
- Monitor record deletion where logging is implemented.
- Identify responsible user accounts.
- Display activity dates and times.
- Support administrative accountability.

### 10. Database Backup and Restore

- Create database backup files.
- View backup history.
- Download database backups.
- Upload compatible database files.
- Validate database integrity.
- Verify required database tables.
- Create a safety backup before restoration.
- Restore valid database backups.
- Restrict backup and restoration to administrators.

---

## User Roles

The system is designed exclusively for authorized barangay personnel.

| User Role | Responsibilities |
|---|---|
| Administrator | Manages staff accounts, administrative functions, activity logs, and database backup and restoration. |
| Barangay Secretary | Manages household and resident records, searches information, and prepares reports according to assigned permissions. |
| Barangay Health Worker | Accesses relevant household and resident information according to assigned permissions. |

### Access Restrictions

- Only authorized personnel can access the system.
- Users must log in using valid credentials.
- Administrative functions are restricted to authorized accounts.
- Residents cannot create their own accounts.
- Residents do not have direct access to the application.

---

## Technologies Used

### Backend

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Web application framework |
| SQLAlchemy | Object-relational mapping |
| Flask-SQLAlchemy | Flask database integration |
| Werkzeug | Password hashing and security utilities |

### Frontend

| Technology | Purpose |
|---|---|
| HTML5 | Web page structure |
| CSS3 | User interface design and styling |
| Jinja2 | Dynamic HTML template rendering |

### Database

| Technology | Purpose |
|---|---|
| SQLite | Relational database management |

### Development Tools

| Tool | Purpose |
|---|---|
| Visual Studio Code | Source code development |
| Git | Version control |
| GitHub | Repository management |
| Pytest | Automated system testing |
| Web Browser | Application access and testing |

---

## System Architecture

The application follows a three-layer web-based architecture.

```mermaid
flowchart TD
    A[Authorized Barangay Personnel]
    A --> B[Presentation Layer]
    B --> C[Application Layer]
    C --> D[Data Layer]

    B --> E[HTML, CSS and Jinja2]
    C --> F[Python and Flask]
    F --> G[Authentication]
    F --> H[Data Validation]
    F --> I[Reporting]
    F --> J[Backup and Restore]

    D --> K[SQLAlchemy]
    K --> L[(SQLite Database)]
```

### Presentation Layer

Responsible for displaying the user interface, including:

- Login page.
- Dashboard.
- Household management pages.
- Resident management pages.
- Forms and tables.
- Demographic reports.
- Activity logs.
- Backup and restoration pages.

### Application Layer

Responsible for processing application operations, including:

- Flask routes.
- Authentication.
- Role-based access control.
- Data validation.
- Business logic.
- Report generation.
- Database backup and restoration.

### Data Layer

Responsible for storing and retrieving application information
using SQLite and SQLAlchemy.

---

## Database Design

The major database models described in the case study include:

| Database Model | Description |
|---|---|
| Users | Stores authorized user accounts and roles. |
| Households | Stores registered household information. |
| Residents | Stores individual resident information. |
| Activity Logs | Stores selected user activities. |
| Pipeline Logs | Stores pipeline-related information according to its implementation. |

### Conceptual Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ ACTIVITY_LOGS : performs
    HOUSEHOLDS ||--o{ RESIDENTS : contains

    USERS {
        int user_id PK
        string username
        string password_hash
        string role
        boolean account_status
    }

    HOUSEHOLDS {
        int household_id PK
        string household_code
        string household_head
        string address
        string purok
    }

    RESIDENTS {
        int resident_id PK
        int household_id FK
        string resident_name
        date birth_date
        string sex
    }

    ACTIVITY_LOGS {
        int log_id PK
        int user_id FK
        string action
        string description
        datetime timestamp
    }
```

Note: This diagram represents the conceptual database design.
Actual field names and relationships should follow the implemented
SQLAlchemy models.

---

## Project Structure

The following is an illustrative project structure. Actual filenames
may vary according to the repository implementation.

```text
barangay-household-profiling-system/
│
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── images/
│   │
│   └── templates/
│       ├── login.html
│       ├── dashboard.html
│       ├── households.html
│       ├── household_form.html
│       ├── residents.html
│       ├── resident_form.html
│       ├── users.html
│       ├── user_form.html
│       ├── activity_logs.html
│       ├── reports.html
│       └── backup_restore.html
│
├── instance/
│   └── barangay.db
│
├── tests/
│   └── test_households_residents.py
│
├── venv/
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

The virtual environment, private database files, and database
backups should not be committed to GitHub.

---

## Installation and Setup

### Prerequisites

Before running the application, make sure the following are installed:

- Python
- Git
- Visual Studio Code
- pip package manager
- Web browser

### Step 1: Clone the Repository

```bash
git clone https://github.com/jayrcadorna2-lang/barangay-household-profiling-system.git
```

### Step 2: Open the Project Directory

```bash
cd barangay-household-profiling-system
```

Open the project in Visual Studio Code:

```bash
code .
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

For Windows Command Prompt:

```cmd
venv\Scripts\activate
```

For Git Bash:

```bash
source venv/Scripts/activate
```

For Linux or macOS:

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python run.py
```

### Step 7: Access the Application

Open the local address displayed in the terminal.

For example:

```text
http://127.0.0.1:8000
```

The actual port depends on the configuration in `run.py`.

Log in using an authorized account configured for the application.

---

## Database Management

The system uses SQLite as its primary database.

The local database is stored in the application's instance directory:

```text
instance/barangay.db
```

The database stores:

- User accounts.
- Household information.
- Resident information.
- Activity logs.
- Pipeline logs where implemented.

### Database Backup

To create a database backup:

1. Log in using an Administrator account.
2. Open the Database Backup and Restore module.
3. Select Create Database Backup.
4. Wait for the backup operation to finish.
5. Verify that the backup appears in the backup history.
6. Download and store the backup in a secure location.

### Database Restoration

To restore a database backup:

1. Log in using an Administrator account.
2. Open the Database Backup and Restore module.
3. Select a valid database backup file.
4. Enter the required confirmation phrase:

```text
RESTORE DATABASE
```

5. Confirm the restoration operation.
6. Wait for the restoration process to finish.
7. Verify that the restored records are correct.
8. Log in again if required.

A safety backup is created before the current database is replaced.

---

## System Testing

The application uses Pytest for automated testing.

### Running Automated Tests

Activate the virtual environment and execute:

```bash
python -m pytest -v
```

### Household and Resident Test Cases

| Test Case | Expected Result |
|---|---|
| Add Household | Household record is successfully saved. |
| Duplicate Household Code | Duplicate household code is rejected. |
| Add Resident | Resident record is successfully saved. |
| Resident Age Calculation | Resident age is calculated correctly. |
| Resident Age Group | Resident is assigned to the correct age group. |

### Additional Functional Testing

| Module | Expected Result |
|---|---|
| Valid Login | Authorized user gains access. |
| Invalid Login | Unauthorized access is denied. |
| User Management | Staff accounts can be managed. |
| Household Management | Household records can be managed. |
| Resident Management | Resident records can be managed. |
| Data Validation | Invalid information is rejected. |
| Search and Filtering | Matching records are displayed. |
| Demographic Reports | Population summaries are generated. |
| Activity Logs | Selected user activities are recorded. |
| Database Backup | A valid backup file is created. |
| Database Restore | A compatible database is restored. |
| Access Control | Restricted users cannot access unauthorized functions. |

Final test results should be documented after execution.

### Evaluation Criteria

The system should be evaluated according to:

- Functionality.
- Usability.
- Reliability.
- Security.
- Maintainability.
- Performance.
- Data integrity.

---

## Security and Data Privacy

The application handles confidential household and resident
information. Appropriate security and privacy practices must
be observed.

### Security Features

- Account-based authentication.
- Password hashing.
- Role-based access control.
- Session management.
- Account activation and deactivation.
- Input validation.
- Administrative activity monitoring.
- Database backup and restoration.

### Data Privacy Guidelines

- Do not publish actual resident information on GitHub.
- Do not expose usernames and passwords.
- Do not upload confidential database files.
- Do not commit secret keys.
- Restrict access to authorized barangay personnel.
- Store database backups in secure locations.
- Review compliance with Republic Act No. 10173,
  also known as the Data Privacy Act of 2012.

### Recommended `.gitignore`

```gitignore
# Python cache files
__pycache__/
*.pyc
*.pyo

# Virtual environment
venv/
.venv/

# Environment variables
.env
.env.*

# Database files
instance/
*.db
*.sqlite
*.sqlite3

# Database backups
backups/

# Testing cache
.pytest_cache/

# Coverage files
.coverage
htmlcov/

# IDE settings
.vscode/

# Operating system files
.DS_Store
Thumbs.db
```

Before production deployment, additional security measures such
as CSRF protection, secure secret-key management, HTTPS, and
secure deployment configurations should be implemented and tested.

---

## Scope and Limitations

### Scope

The application covers the following functions:

- User authentication.
- Staff account management.
- Household profiling.
- Resident profiling.
- Data validation.
- Search and filtering.
- Demographic reporting.
- Activity monitoring.
- Database backup and restoration.

### Limitations

- The system is intended for Barangay Libsong East.
- Access is restricted to authorized barangay personnel.
- Residents do not have individual accounts.
- The application uses SQLite for database storage.
- Report accuracy depends on the information entered by users.
- The system does not independently verify submitted information.
- External government database integration is outside the
  confirmed scope.
- Public internet deployment is outside the confirmed scope.
- The system does not replace legally required government records.

---


## System Screenshots

The following screenshots showcase the major features and user
interfaces of the Barangay Household Profiling and Demographic
Report System.

### 1. Login Page

Provides secure authentication for authorized barangay personnel.

![Login Page](screenshots/login.png)

---

### 2. Dashboard

Displays the system overview, population summaries, and navigation
to the major system modules.

![Dashboard](screenshots/dashboard.png)

---

### 3. Household Management

Allows authorized personnel to view, search, and manage household
records organized by Purok.

![Household Management](screenshots/household.png)

---

### 4. Household Registration Form

Provides a form for registering new household information.

![Household Registration](screenshots/household_form.png)

---

### 5. Resident Management

Displays registered residents and provides record management,
searching, and filtering functions.

![Resident Management](screenshots/resident.png)

---

### 6. Resident Registration Form

Allows authorized personnel to register residents and associate
them with their respective households.

![Resident Registration](screenshots/resident_form.png)

---

### 7. User Management

Allows administrators to manage authorized barangay staff accounts
and their assigned roles.

![User Management](screenshots/user_management.png)

---

### 8. Activity Logs

Displays recorded user activities for administrative monitoring
and accountability.

![Activity Logs](screenshots/activity_logs.png)

---

### 9. Demographic Reports

Presents population statistics, demographic summaries, and
graphical representations of resident information.

![Demographic Reports](screenshots/demographic_report.png)

---

### 10. Printable Demographic Report

Provides a printable format for demographic information and
barangay population reports.

![Printable Report](screenshots/print_report.png)

---

### 11. Database Backup and Restore

Allows administrators to create, download, validate, and restore
database backup files.

![Database Backup and Restore](screenshots/database_backup.png)

---

### Login Page

<!--
![Login Page](screenshots/login.png)
-->

### Dashboard

<!--
![Dashboard](screenshots/dashboard.png)
-->

### Household Management

<!--
![Household Management](screenshots/household_management.png)
-->

### Household Registration Form

<!--
![Household Registration](screenshots/register_household.png)
-->

### Resident Management

<!--
![Resident Management](screenshots/resident_management.png)
-->

### Resident Registration Form

<!--
![Resident Registration](screenshots/register_risedents.png)
-->

### User Management

<!--
![User Management](screenshots/user_management.png)
-->

### Activity Logs

<!--
![Activity Logs](screenshots/activity_logs.png)
-->

### Demographic Reports

<!--
![Demographic Reports](screenshots/demographic_reports.png)
-->

### Printable Demographic Report

<!--
![Printable Report](screenshots/print_report.png)
-->

### Database Backup and Restore

<!--
![Database Backup and Restore](screenshots/database_backup.png)
-->

---

## Future Improvements

The following improvements are recommended for future versions:

- [ ] Enhanced demographic charts and visualizations.
- [ ] More flexible Purok-based reporting.
- [ ] Additional report printing options.
- [ ] Excel and CSV report export.
- [ ] Automated database backup scheduling.
- [ ] Enhanced security and CSRF protection.
- [ ] Secure production deployment.
- [ ] Migration to PostgreSQL or another scalable database.
- [ ] Improved mobile responsiveness.
- [ ] Advanced search and filtering.
- [ ] Additional user activity monitoring.
- [ ] Comprehensive user acceptance testing.
- [ ] Barangay personnel training.
- [ ] Additional data privacy controls.

---

## Conclusion

The Barangay Household Profiling and Demographic Report System
demonstrates how Python-based web applications can support
barangay information management.

Through centralized database storage, household and resident
management, data validation, demographic reporting, activity
monitoring, and database backup and restoration, the application
provides an organized alternative to traditional record management.

The system aims to improve administrative efficiency and support
community planning while maintaining controlled access to
confidential information.

Its overall effectiveness should be confirmed through functional
testing, user acceptance testing, and continued evaluation within
the intended barangay environment.

---

## References

1. Python Software Foundation.
   [Python Documentation](https://docs.python.org/3/)

2. Pallets Projects.
   [Flask Documentation](https://flask.palletsprojects.com/)

3. SQLAlchemy.
   [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

4. SQLite.
   [SQLite Documentation](https://www.sqlite.org/docs.html)

5. Pallets Projects.
   [Jinja Documentation](https://jinja.palletsprojects.com/)

6. Mozilla Developer Network.
   [HTML Documentation](https://developer.mozilla.org/en-US/docs/Web/HTML)

7. Mozilla Developer Network.
   [CSS Documentation](https://developer.mozilla.org/en-US/docs/Web/CSS)

8. Republic of the Philippines.
   [Republic Act No. 10173 - Data Privacy Act of 2012](https://lawphil.net/statutes/repacts/ra2012/ra_10173_2012.html)

---

## Acknowledgment

The developers would like to express their appreciation to their
instructor, Carl Gustaf Patrick B. Ferrer, for his guidance and
support throughout the development of this project.

This project was developed as an academic requirement for
ELEC 4 - Python Programming under the Bachelor of Science in
Information Technology program.

---

## Repository

[Barangay Household Profiling and Demographic Report System](https://github.com/jayrcadorna2-lang/barangay-household-profiling-system)

---

<div align="center">

### Barangay Household Profiling and Demographic Report System

**Barangay Libsong East, Lingayen, Pangasinan**

Developed by IV-BSIT-A | December 2026

**Absalon • Cadorna • Yapit**

</div>