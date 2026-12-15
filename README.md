# Restaurant Management System

A Django web app for running a restaurant: menu, tables with QR codes, orders and live order notifications.

## Features

- Staff login and dashboard (orders, available tables, revenue)
- Menu categories and items, managed from the Django admin
- Tables with QR code generation
- Customer menu and ordering page for each table
- Order status tracking with real-time updates (Django Channels)

## Requirements

- Python 3.12 or newer
- Git

## Run it locally

```bash
git clone https://github.com/U-manch/restaurant-management-system.git
cd restaurant-management-system
python -m venv venv
```

Activate the virtual environment:

| Terminal | Command |
|---|---|
| Git Bash (Windows) | `source venv/Scripts/activate` |
| CMD / PowerShell | `venv\Scripts\activate` |
| Linux / macOS | `source venv/bin/activate` |

Then install and start:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## First use

The database starts empty.

1. Open http://127.0.0.1:8000/admin/ and log in.
2. Add categories, menu items and tables.
3. Open http://127.0.0.1:8000/ for the dashboard.
4. Customer menu for table 1: http://127.0.0.1:8000/menu/customer/?table=1

Public user registration is not built yet.
