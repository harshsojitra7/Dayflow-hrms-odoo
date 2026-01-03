from flask import render_template, redirect, url_for, flash, request
from urllib.parse import urlparse
from flask_login import login_user, logout_user, current_user
from app import db
from app.auth import bp
from app.models import User, Employee

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        login_id = request.form['login_id']  # Can be either login_id or email
        password = request.form['password']
        
        # Try to find user by login_id first, then by email
        user = User.query.filter_by(login_id=login_id).first()
        if not user:
            user = User.query.filter_by(email=login_id).first()
        
        if user is None or not user.check_password(password):
            flash('Invalid login ID/email or password')
            return redirect(url_for('auth.login'))
        
        login_user(user)
        
        # If user needs to change password, redirect to change password page
        if user.needs_password_change:
            return redirect(url_for('auth.change_password'))
        
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('main.index')
        return redirect(next_page)
    
    return render_template('auth/login.html')

@bp.route('/signup', methods=['GET', 'POST'])
def signup():
    # Signup is disabled - only admins can create employees
    flash('Employee registration is restricted. Please contact your HR administrator.')
    return redirect(url_for('auth.login'))

@bp.route('/change-password', methods=['GET', 'POST'])
def change_password():
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        current_password = request.form['current_password']
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        if not current_user.check_password(current_password):
            flash('Current password is incorrect')
            return redirect(url_for('auth.change_password'))
        
        if new_password != confirm_password:
            flash('New passwords do not match')
            return redirect(url_for('auth.change_password'))
        
        if len(new_password) < 8:
            flash('Password must be at least 8 characters long')
            return redirect(url_for('auth.change_password'))
        
        current_user.set_password(new_password)
        current_user.needs_password_change = False
        db.session.commit()
        
        flash('Password changed successfully!')
        return redirect(url_for('main.index'))
    
    return render_template('auth/change_password.html')

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
