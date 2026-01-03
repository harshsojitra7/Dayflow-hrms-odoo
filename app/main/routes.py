from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.main import bp
from app.models import User, Employee, Attendance, Leave
from datetime import datetime, date
from sqlalchemy import and_

@bp.route('/')
@bp.route('/index')
@login_required
def index():
    if current_user.role == 'admin':
        return redirect(url_for('main.admin_employees'))
    
    employee = current_user.employee
    return render_template('main/dashboard.html', employee=employee)

@bp.route('/admin/employees')
@login_required
def admin_employees():
    # Check if user is admin
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('main.index'))
    
    # Get all employees with their attendance status for today
    employees = Employee.query.all()
    
    employee_data = []
    today = date.today()
    
    for emp in employees:
        # Check today's attendance
        attendance = Attendance.query.filter_by(
            employee_id=emp.id,
            date=today
        ).first()
        
        # Check if on approved leave today
        leave = Leave.query.filter(
            and_(
                Leave.employee_id == emp.id,
                Leave.status == 'Approved',
                Leave.start_date <= today,
                Leave.end_date >= today
            )
        ).first()
        
        # Determine status
        if leave:
            status = 'leave'  # ✈️ Airplane icon
        elif attendance and attendance.check_in:
            status = 'present'  # 🟢 Green dot
        else:
            status = 'absent'  # 🟡 Yellow dot
        
        employee_data.append({
            'employee': emp,
            'user': emp.user,
            'status': status
        })
    
    return render_template('main/admin_employees.html', 
                         employees=employee_data)

@bp.route('/admin/employee/<int:employee_id>')
@login_required
def view_employee(employee_id):
    # Check if user is admin
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('main.index'))
    
    employee = Employee.query.get_or_404(employee_id)
    
    # Get attendance history (last 30 records)
    attendances = Attendance.query.filter_by(
        employee_id=employee.id
    ).order_by(Attendance.date.desc()).limit(30).all()
    
    # Get leave requests
    leaves = Leave.query.filter_by(
        employee_id=employee.id
    ).order_by(Leave.created_at.desc()).all()
    
    return render_template('main/view_employee.html',
                         employee=employee,
                         attendances=attendances,
                         leaves=leaves,
                         readonly=True)

@bp.route('/admin/employee/add', methods=['GET', 'POST'])
@login_required
def add_employee():
    # Check if user is admin
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        from datetime import datetime
        from werkzeug.utils import secure_filename
        import os
        from flask import current_app
        import uuid
        
        # Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        job_position = request.form.get('job_position')
        department = request.form.get('department')
        phone = request.form.get('phone')
        salary = request.form.get('salary')
        address = request.form.get('address')
        joining_date_str = request.form['joining_date']
        joining_date = datetime.strptime(joining_date_str, '%Y-%m-%d').date()
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already exists. Please use a different email.')
            return redirect(url_for('main.add_employee'))
        
        # Generate Login ID using Employee model method
        login_id = Employee.generate_login_id(first_name, last_name, joining_date.year)
        
        # Generate random password
        random_password = Employee.generate_random_password()
        
        # Create User
        user = User(email=email, login_id=login_id, role='employee', needs_password_change=True)
        user.set_password(random_password)
        db.session.add(user)
        db.session.flush()  # Get user.id
        
        # Handle profile picture upload
        profile_picture_path = None
        if 'profile_picture' in request.files:
            file = request.files['profile_picture']
            if file and file.filename != '':
                def allowed_file(filename):
                    return '.' in filename and \
                           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
                
                if allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    unique_filename = f"{uuid.uuid4().hex}_{filename}"
                    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
                    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
                    file.save(filepath)
                    profile_picture_path = f"uploads/{unique_filename}"
        
        # Create Employee
        employee = Employee(
            user_id=user.id,
            first_name=first_name,
            last_name=last_name,
            job_position=job_position,
            department=department,
            phone=phone,
            address=address,
            salary=float(salary) if salary else None,
            joining_date=joining_date,
            profile_picture=profile_picture_path
        )
        db.session.add(employee)
        db.session.commit()
        
        flash(f'Employee created successfully! Login ID: {login_id}, Temporary Password: {random_password}', 'success')
        return redirect(url_for('main.admin_employees'))
    
    return render_template('main/add_employee.html')

@bp.route('/profile')
@login_required
def profile():
    employee = current_user.employee
    return render_template('main/profile.html', employee=employee)

@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    employee = current_user.employee
    
    if request.method == 'POST':
        # Handle profile photo upload
        if 'profile_picture' in request.files:
            file = request.files['profile_picture']
            if file and file.filename != '':
                from werkzeug.utils import secure_filename
                import os
                from flask import current_app
                
                # Check if file extension is allowed
                def allowed_file(filename):
                    return '.' in filename and \
                           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']
                
                if allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    # Create unique filename
                    import uuid
                    unique_filename = f"{uuid.uuid4().hex}_{filename}"
                    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
                    
                    # Ensure upload directory exists
                    os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
                    
                    file.save(filepath)
                    # Store relative path for database
                    employee.profile_picture = f"uploads/{unique_filename}"
        
        employee.phone = request.form['phone']
        employee.address = request.form['address']
        
        db.session.commit()
        flash('Your profile has been updated.')
        return redirect(url_for('main.profile'))
    
    return render_template('main/edit_profile.html', employee=employee)

@bp.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
        
    total_employees = Employee.query.count()
    pending_leaves = Leave.query.filter_by(status='Pending').count()
    today_attendance = Attendance.query.filter_by(date=date.today()).count()
    
    return render_template('main/admin_dashboard.html', 
                         total_employees=total_employees,
                         pending_leaves=pending_leaves,
                         today_attendance=today_attendance)

@bp.route('/admin/employees/list')
@login_required
def employee_list():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    employees = Employee.query.all()
    return render_template('main/employee_list.html', employees=employees)

@bp.route('/admin/leaves', methods=['GET', 'POST'])
@login_required
def leave_approvals():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        leave_id = request.form['leave_id']
        action = request.form['action']
        comment = request.form.get('comment', '')
        
        leave = Leave.query.get(leave_id)
        if leave:
            if action == 'approve':
                leave.status = 'Approved'
            elif action == 'reject':
                leave.status = 'Rejected'
            leave.admin_comment = comment
            db.session.commit()
            flash(f'Leave request {action}d.')
            
    leaves = Leave.query.filter_by(status='Pending').order_by(Leave.created_at).all()
    return render_template('main/leave_approvals.html', leaves=leaves)
