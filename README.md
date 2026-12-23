# TaskFlow

**TaskFlow** is a task management web application built with Django.

It helps users organize their tasks, manage deadlines, track progress, and stay productive.

## Features

### Authentication
- User registration
- User login and logout
- User profile page
- Custom user model
- Unique email addresses

### Task Management
- Create new tasks
- Edit existing tasks
- Delete tasks
- Mark tasks as completed or pending
- Set task due dates
- User-specific task management

### Task Organization
- Search tasks by title and description
- Filter tasks by completion status
- Sort tasks by creation date
- Sort tasks by due date
- Paginate task lists
- Detect overdue tasks

### Security
- Login-required task views
- Users can only access their own tasks
- POST-only task deletion and status updates
- CSRF protection

## Technologies

- Python 3.12
- Django 5.2
- SQLite
- HTML5
- CSS3
- Git
- GitHub

## Project Structure

```text
TaskFlow/
├── apps/
│   ├── accounts/
│   └── tasks/
├── config/
├── templates/
│   ├── accounts/
│   └── tasks/
├── manage.py
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sajadzne/TaskFlow.git
cd TaskFlow
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Running Tests

```bash
python manage.py test apps.accounts apps.tasks
```

## Code Formatting

```bash
python -m black --check apps/
```

## License

This project is currently intended for educational and personal use.