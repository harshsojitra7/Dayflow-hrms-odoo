"""
Quick script to update existing database with login_id field
"""
from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    # Update admin user
    admin = User.query.filter_by(email='admin@dayflow.com').first()
    if admin and not admin.login_id:
        admin.login_id = 'OIADMI20260001'
        admin.needs_password_change = False
        print(f"Updated admin: Login ID = {admin.login_id}")
    
    # Update employee user  
    emp_user = User.query.filter_by(email='employee@dayflow.com').first()
    if emp_user and not emp_user.login_id:
        emp_user.login_id = 'OIJODO20260001'
        emp_user.needs_password_change = False
        print(f"Updated employee: Login ID = {emp_user.login_id}")
    
    db.session.commit()
    print("\nDatabase updated successfully!")
    print("\nYou can now login with:")
    print("Admin - Login ID: OIADMI20260001, Password: admin123")
    print("Employee - Login ID: OIJODO20260001, Password: emp123")
