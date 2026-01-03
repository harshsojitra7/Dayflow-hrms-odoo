from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login
import secrets
import string

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    login_id = db.Column(db.String(20), index=True, unique=True)  # Auto-generated login ID
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='employee')  # 'admin' or 'employee'
    is_active = db.Column(db.Boolean, default=True)
    needs_password_change = db.Column(db.Boolean, default=True)  # For first-time password change
    employee = db.relationship('Employee', backref='user', uselist=False, lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login.user_loader
def load_user(id):
    return User.query.get(int(id))

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    first_name = db.Column(db.String(64))
    last_name = db.Column(db.String(64))
    job_position = db.Column(db.String(64))
    department = db.Column(db.String(64))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    salary = db.Column(db.Float)
    joining_date = db.Column(db.Date, default=datetime.utcnow)
    profile_picture = db.Column(db.String(120))  # Path to image
    
    attendances = db.relationship('Attendance', backref='employee', lazy='dynamic')
    leaves = db.relationship('Leave', backref='employee', lazy='dynamic')

    @staticmethod
    def generate_login_id(first_name, last_name, joining_year):
        """
        Generate login ID in format: OI[FirstName2][LastName2][Year][SerialNum]
        Example: OIJODO20220001
        """
        # Get first 2 letters of first and last name
        first_two = first_name[:2].upper() if len(first_name) >= 2 else first_name.upper().ljust(2, 'X')
        last_two = last_name[:2].upper() if len(last_name) >= 2 else last_name.upper().ljust(2, 'X')
        
        # Count existing employees for this year to get serial number
        year_str = str(joining_year)
        prefix = f"OI{first_two}{last_two}{year_str}"
        
        # Get all login IDs that start with this prefix to find the next serial number
        from sqlalchemy import func
        existing_ids = db.session.query(User.login_id).filter(
            User.login_id.like(f"{prefix}%")
        ).all()
        
        # Find the highest serial number
        max_serial = 0
        for (login_id,) in existing_ids:
            try:
                serial = int(login_id[-4:])  # Last 4 digits
                if serial > max_serial:
                    max_serial = serial
            except:
                pass
        
        # Increment and format
        new_serial = max_serial + 1
        login_id = f"{prefix}{new_serial:04d}"
        
        return login_id
    
    @staticmethod
    def generate_random_password(length=12):
        """Generate a random password for first-time use"""
        characters = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(characters) for _ in range(length))
        return password

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow, index=True)
    check_in = db.Column(db.DateTime)
    check_out = db.Column(db.DateTime)
    status = db.Column(db.String(20))  # Present, Absent, Half-day, Leave

class Leave(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    leave_type = db.Column(db.String(50))  # Paid, Sick, Unpaid
    reason = db.Column(db.String(200))
    status = db.Column(db.String(20), default='Pending')  # Pending, Approved, Rejected
    admin_comment = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
