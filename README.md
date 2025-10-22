# Notes Application

A full-featured note-taking application built with Django that allows users to create, organize, and manage their notes with labels and rich text formatting.

## Features

- User authentication (register, login, logout)
- Create, read, update, and delete notes
- Organize notes with labels
- Mark notes as pinned for quick access
- Responsive design for all devices
- Multi-language support
- User profile management

## Project Structure

```
notesproject/
├── notes/                    # Notes application
│   ├── migrations/           # Database migrations
│   ├── static/               # Static files (CSS, JS, images)
│   ├── templates/notes/      # HTML templates
│   ├── __init__.py
│   ├── admin.py              # Admin configuration
│   ├── apps.py               # App configuration
│   ├── forms.py              # Form definitions
│   ├── models.py             # Database models
│   ├── urls.py               # URL routing
│   └── views.py              # View functions
├── users/                    # Users application
│   ├── migrations/
│   ├── templates/users/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── notesproject/             # Project configuration
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py           # Django settings
│   ├── urls.py               # Main URL configuration
│   └── wsgi.py
├── static/                   # Global static files
├── templates/                # Base templates
├── .gitignore
├── db.sqlite3               # SQLite database (not in version control)
├── manage.py                # Django management script
└── requirements.txt         # Python dependencies
```

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Git

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/notesapp.git
   cd notesapp
   ```

2. **Create and activate a virtual environment**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up the database**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (admin) account**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin user.

6. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

## Running the Application

1. **Start the development server**
   ```bash
   python manage.py runserver
   ```

2. **Access the application**
   - Open your web browser and go to: http://127.0.0.1:8000/
   - Admin interface: http://127.0.0.1:8000/admin/

## Available Commands

- Run tests: `python manage.py test`
- Create migrations: `python manage.py makemigrations`
- Apply migrations: `python manage.py migrate`
- Run development server: `python manage.py runserver`
- Create superuser: `python manage.py createsuperuser`

## Environment Variables

Create a `.env` file in the project root with the following variables:

```
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Django](https://www.djangoproject.com/)
- [Bootstrap](https://getbootstrap.com/)
- [Font Awesome](https://fontawesome.com/)
- [Crispy Forms](https://django-crispy-forms.readthedocs.io/)

---

**Happy Note Taking!** 📝
