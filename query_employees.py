"""
Query database to get all employee and user details
"""
from app import create_app, db
from app.models import User, Employee, Attendance, Leave
from datetime import date

app = create_app()

with app.app_context():
    print("=" * 80)
    print("CURRENT DATABASE EMPLOYEES")
    print("=" * 80)
    
    employees = Employee.query.all()
    
    for emp in employees:
        user = emp.user
        print(f"\n{'=' * 80}")
        print(f"Employee ID: {emp.id}")
        print(f"Login ID: {user.login_id}")
        print(f"Email: {user.email}")
        print(f"Role: {user.role}")
        print(f"Name: {emp.first_name} {emp.last_name}")
        print(f"Job Position: {emp.job_position or 'N/A'}")
        print(f"Department: {emp.department or 'N/A'}")
        print(f"Phone: {emp.phone or 'N/A'}")
        print(f"Joining Date: {emp.joining_date}")
        print(f"Salary: {emp.salary or 'N/A'}")
        print(f"Address: {emp.address or 'N/A'}")
        
        # Check today's attendance
        today = date.today()
        attendance = Attendance.query.filter_by(
            employee_id=emp.id,
            date=today
        ).first()
        
        if attendance:
            print(f"Today's Attendance: Checked In at {attendance.check_in}")
            if attendance.check_out:
                print(f"                    Checked Out at {attendance.check_out}")
        else:
            print("Today's Attendance: Not checked in")
        
        # Check leaves
        leave_count = Leave.query.filter_by(employee_id=emp.id).count()
        print(f"Total Leave Requests: {leave_count}")
        
    print(f"\n{'=' * 80}")
    print(f"Total Employees: {len(employees)}")
    print("=" * 80)
