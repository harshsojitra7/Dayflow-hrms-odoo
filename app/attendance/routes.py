from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.attendance import bp
from app.models import Attendance
from datetime import datetime, date

@bp.route('/check_in', methods=['POST'])
@login_required
def check_in():
    employee = current_user.employee
    today = date.today()
    
    # Check if already checked in today
    existing_attendance = Attendance.query.filter_by(employee_id=employee.id, date=today).first()
    
    if existing_attendance:
        flash('You have already checked in today.')
    else:
        attendance = Attendance(employee_id=employee.id, date=today, check_in=datetime.now(), status='Present')
        db.session.add(attendance)
        db.session.commit()
        flash('Checked in successfully!')
        
    return redirect(url_for('main.index'))

@bp.route('/check_out', methods=['POST'])
@login_required
def check_out():
    employee = current_user.employee
    today = date.today()
    
    attendance = Attendance.query.filter_by(employee_id=employee.id, date=today).first()
    
    if not attendance:
        flash('You need to check in first.')
    elif attendance.check_out:
        flash('You have already checked out today.')
    else:
        attendance.check_out = datetime.now()
        db.session.commit()
        flash('Checked out successfully!')
        
    return redirect(url_for('main.index'))

@bp.route('/history')
@login_required
def history():
    employee = current_user.employee
    attendances = Attendance.query.filter_by(employee_id=employee.id).order_by(Attendance.date.desc()).all()
    return render_template('attendance/history.html', attendances=attendances)
