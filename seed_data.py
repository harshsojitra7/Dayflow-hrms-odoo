from app import create_app, db
from app.models import User, Employee

app = create_app()

with app.app_context():
    # Create Admin User
    if not User.query.filter_by(email='admin@dayflow.com').first():
        admin_user = User(email='admin@dayflow.com', role='admin')
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created: admin@dayflow.com / admin123")
    else:
        print("Admin user already exists.")

    # Create Test Employee
    if not User.query.filter_by(email='employee@dayflow.com').first():
        emp_user = User(email='employee@dayflow.com', role='employee')
        emp_user.set_password('emp123')
        db.session.add(emp_user)
        db.session.flush()
        
        employee = Employee(
            user_id=emp_user.id,
            first_name='John',
            last_name='Doe',
            job_position='Software Engineer',
            department='Engineering',
            phone='1234567890',
            address='123 Tech Street'
        )
        db.session.add(employee)
        db.session.commit()
        print("Test employee created: employee@dayflow.com / emp123")
    else:
        print("Test employee already exists.")
