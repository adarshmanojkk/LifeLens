# LifeLens

A personal photo journal to capture, organize and revisit
the little moments that make life meaningful.

LifeLens provides a private digital space where users can
document their experiences through photographs, descriptions,
locations and personalized categories.

## Features

- User registration, login and logout
- Create, view, edit and delete journal entries
- Optional photo uploads
- Personalized category management
- Search, category filtering and date sorting
- User-specific journal and photo access
- Automatic cleanup of replaced and deleted photos
- Responsive design
- FAQ and contact form
- Django administration panel
- Automated testing

## Screenshots

### Landing Page
![Landing Page](screenshots/landing.png)

### Registration
![Registration](screenshots/register.png)

### Journal Dashboard
![Dashboard](screenshots/dashboard.png)

### Memory Detail
![Memory Detail](screenshots/entry-detail.png)

### Create Entry
![Create Entry](screenshots/create-entry.png)

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Backend programming |
| Django | Web framework |
| SQLite | Database |
| HTML5 | Page structure |
| CSS3 | Custom styling |
| Bootstrap 5 | Responsive interface |
| Pillow | Image handling |
| Git | Version control |

## Installation

Clone this repository and navigate to the project directory.

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference:

```bash
cp .env.example .env
```

Generate a Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Replace the placeholder SECRET_KEY in `.env` with the generated key.

Apply database migrations:

```bash
python manage.py migrate
```

Start the development server:

```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000/

## Automated Testing

```bash
python manage.py test
```

## Project Structure

- `Journal/` - Journal and category management
- `accounts/` - User authentication
- `config/` - Project configuration
- `templates/` - Shared HTML templates
- `static/` - Stylesheets and public assets
- `screenshots/` - Application screenshots

## Privacy

User accounts, journal entries and uploaded personal photos
are not included in this repository. Sensitive configuration
is managed through environment variables.

## Project Status

Functional development version.
Production deployment requires additional security
and infrastructure configuration.

## Author

Adarsh Manoj