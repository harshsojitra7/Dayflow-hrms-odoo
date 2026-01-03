🚀 Dayflow – HRMS (Odoo Hackathon Project)

Dayflow is a lightweight Human Resource Management System (HRMS) built using Flask, designed to manage core HR operations such as authentication, attendance, and leave management.
This project was developed as part of the Odoo Hackathon, focusing on clean architecture, modular design, and real-world HR workflows.

✨ Features

Admin & Employee Authentication

Attendance Management

Leave Management

Modular Flask Blueprint Architecture

Easily extensible for ERP-scale features

Tech Stack

Backend: Python (Flask)

Architecture: Modular / Blueprint-based

Environment: Python 3.x

Database: Ready for integration (SQLite / PostgreSQL / MySQL)

📂 Project Structure
dayflow/
├── app/
│   ├── auth/
│   ├── attendance/
│   ├── leave/
│   └── __init__.py
├── migrations/
├── requirements.txt
├── run.py
└── README.md

🔐 Demo Login Credentials
Admin
Login ID : OIADMI20260001
Email    : admin@dayflow.com
Password : admin123

Employee (John Doe)
Login ID : OIJODO20260001
Email    : employee@dayflow.com
Password : emp123

⚠️ These credentials are for demo/testing purposes only.

▶️ How to Run
git clone https://github.com/harshsojitra7/Dayflow-hrms-odoo.git
cd dayflow
pip install -r requirements.txt
python run.py
