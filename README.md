CHEMICAL EQUIPMENT VISUALIZER

This project is a full-stack application used to upload chemical equipment CSV data, visualize summaries and charts, and download a PDF report.

The project includes:

Web Application (React)

Desktop Application (PyQt5)

Backend API (Django + REST Framework)

PROJECT FEATURES

Upload CSV file

Display summary:
• Total Equipment
• Average Flowrate
• Average Pressure
• Average Temperature

Bar chart showing equipment type distribution

Download PDF report on button click

History of last 5 uploads

Gradient silver-white background with bold black text

PROJECT STRUCTURE

chemical_equipment_visualizer

backend

manage.py

backend

api

views.py

models.py

urls.py

web_app

src

App.js

package.json

desktop_app

app.py

sample_equipment_data.csv

README

CSV FILE FORMAT

The CSV file must contain the following columns:

ID, Type, Flowrate, Pressure, Temperature

Example:
1, Pump, 120, 30, 45
2, Valve, 90, 25, 40

BACKEND SETUP (DJANGO)

Step 1: Create virtual environment
python -m venv venv

Step 2: Activate virtual environment

Windows:
venv\Scripts\activate

Mac/Linux:
source venv/bin/activate

Step 3: Install required packages
pip install django djangorestframework pandas matplotlib reportlab django-cors-headers

Step 4: Run migrations
python manage.py makemigrations
python manage.py migrate

Step 5: Start backend server
python manage.py runserver

Backend runs at:
http://127.0.0.1:8000

API ENDPOINTS

POST /api/upload/ Upload CSV and get summary
POST /api/generate_pdf/ Generate and download PDF
GET /api/history/ View last 5 uploads

WEB APPLICATION SETUP (REACT)

Step 1: Open web app folder
cd web_app

Step 2: Install dependencies
npm install

Step 3: Start web application
npm start

Web app runs at:
http://localhost:3000

DESKTOP APPLICATION SETUP (PYQT5)

Step 1: Activate backend virtual environment
venv\Scripts\activate

Step 2: Install desktop dependencies
pip install pyqt5 requests pandas matplotlib

Step 3: Run desktop application
cd desktop_app
python app.py

HOW PDF DOWNLOAD WORKS

User uploads CSV file

Summary and chart are displayed

User clicks Download PDF

CSV is sent to backend

Backend generates PDF

PDF is saved locally

IMPORTANT NOTES

Backend server must be running

Desktop and web apps use the same backend

Creating a new virtual environment for desktop does NOT affect the backend venv

Always activate the correct virtual environment before running the app

TECHNOLOGIES USED

Django
Django REST Framework
React.js
Chart.js
PyQt5
Pandas
Matplotlib
ReportLab

AUTHOR

Veileeswari