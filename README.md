# Service Request & Tracking System

## Overview
The Service Request & Tracking System is a Django-based web application designed to facilitate the management of service requests between customers and technicians. The application allows customers to submit service requests, track their status, and enables technicians to manage and update these requests efficiently.

## Features
- User authentication with role-based access (Customer and Technician)
- Service request creation and tracking
- Management of service categories
- Admin interface for managing users and service requests
- Responsive design with a user-friendly interface

## Project Structure
```
ServiceRequestTrackingSystem
├── manage.py
├── service_request_tracking_system
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts
│   ├── migrations
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── core
│   ├── migrations
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── customers
│   ├── migrations
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── technicians
│   ├── migrations
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── templates
│   └── (html files)
├── static
│   └── (css/js)
├── requirements.txt
├── README.md
└── .gitignore
```

## Technical Requirements
- Python 3.x
- Django 4.x or higher
- PostgreSQL or SQLite (for development)
- HTML, CSS, and JavaScript for frontend
- Git for version control

## Setup Instructions
1. Clone the repository:
   ```
   git clone <repository-url>
   cd ServiceRequestTrackingSystem
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

4. Apply migrations:
   ```
   python manage.py migrate
   ```

5. Create a superuser for the admin interface:
   ```
   python manage.py createsuperuser
   ```

6. Run the development server:
   ```
   python manage.py runserver
   ```

7. Access the application at `http://127.0.0.1:8000/`.

## Usage
- Customers can register, log in, and submit service requests.
- Technicians can log in to view and manage their assigned requests.
- Admins can manage users and service categories through the Django admin interface.

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License - see the LICENSE file for details.