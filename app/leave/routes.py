from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.leave import bp
from app.models import Leave
from datetime import datetime

@bp.route('/apply', methods=['GET', 'POST'])
@login_required
def apply():
    if request.method == 'POST':
        start_date_str = request.form['start_date']
        end_date_str = request.form['end_date']
        leave_type = request.form['leave_type']
        reason = request.form['reason']
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            if end_date < start_date:
                flash('End date cannot be before start date.')
                return redirect(url_for('leave.apply'))
                
            leave = Leave(
                employee_id=current_user.employee.id,
                start_date=start_date,
                end_date=end_date,
                leave_type=leave_type,
                reason=reason
            )
            
            db.session.add(leave)
            db.session.commit()
            
            flash('Leave application submitted successfully.')
            return redirect(url_for('leave.list'))
            
        except ValueError:
            flash('Invalid date format.')
            return redirect(url_for('leave.apply'))
            
    return render_template('leave/apply.html')

@bp.route('/list')
@login_required
def list():
    employee = current_user.employee
    leaves = Leave.query.filter_by(employee_id=employee.id).order_by(Leave.created_at.desc()).all()
    return render_template('leave/list.html', leaves=leaves)
