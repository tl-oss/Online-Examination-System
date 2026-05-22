from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User
from app import db
from app.utils.helpers import log_action, get_client_ip

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role in ['teacher', 'admin']:
            return redirect(url_for('teacher.dashboard'))
        else:
            return redirect(url_for('student.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'
        
        if not username or not password:
            flash('请输入用户名和密码', 'danger')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('用户名或密码错误', 'danger')
            log_action('登录失败', f'用户名不存在: {username}')
            return render_template('login.html')
        
        if user.status != 1:
            flash('账号已被禁用，请联系管理员', 'danger')
            log_action('登录失败', f'账号已禁用: {username}')
            return render_template('login.html')
        
        if not user.check_password(password):
            flash('用户名或密码错误', 'danger')
            log_action('登录失败', f'密码错误: {username}')
            return render_template('login.html')
        
        login_user(user, remember=remember)
        log_action('登录成功', f'用户: {username}, IP: {get_client_ip()}')
        flash(f'欢迎回来，{user.real_name}！', 'success')
        
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        
        if user.role in ['teacher', 'admin']:
            return redirect(url_for('teacher.dashboard'))
        else:
            return redirect(url_for('student.dashboard'))
    
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        real_name = request.form.get('real_name', '').strip()
        role = request.form.get('role', 'student')
        student_no = request.form.get('student_no', '').strip()
        class_name = request.form.get('class_name', '').strip()
        email = request.form.get('email', '').strip()
        
        if not all([username, password, real_name]):
            flash('请填写必填项', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('两次输入的密码不一致', 'danger')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('密码长度不能少于6位', 'danger')
            return render_template('register.html')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return render_template('register.html')
        
        if role == 'student' and student_no and User.query.filter_by(student_no=student_no).first():
            flash('学号已存在', 'danger')
            return render_template('register.html')
        
        if role not in ['student', 'teacher']:
            role = 'student'
        
        user = User(
            username=username,
            real_name=real_name,
            role=role,
            student_no=student_no if role == 'student' else None,
            class_name=class_name if role == 'student' else None,
            email=email,
            status=1
        )
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            log_action('用户注册', f'新用户注册: {username}, 角色: {role}')
            flash('注册成功，请登录', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'注册失败: {str(e)}', 'danger')
            return render_template('register.html')
    
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    username = current_user.username
    logout_user()
    log_action('退出登录', f'用户: {username}')
    flash('已安全退出', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@auth_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        real_name = request.form.get('real_name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        
        if not real_name:
            flash('请输入真实姓名', 'danger')
            return render_template('edit_profile.html')
        
        current_user.real_name = real_name
        current_user.email = email
        current_user.phone = phone
        
        try:
            db.session.commit()
            log_action('修改个人信息', f'用户: {current_user.username}')
            flash('个人信息已更新', 'success')
            return redirect(url_for('auth.profile'))
        except Exception as e:
            db.session.rollback()
            flash(f'更新失败: {str(e)}', 'danger')
    
    return render_template('edit_profile.html')

@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        old_password = request.form.get('old_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not current_user.check_password(old_password):
            flash('原密码错误', 'danger')
            return render_template('change_password.html')
        
        if new_password != confirm_password:
            flash('两次输入的新密码不一致', 'danger')
            return render_template('change_password.html')
        
        if len(new_password) < 6:
            flash('新密码长度不能少于6位', 'danger')
            return render_template('change_password.html')
        
        current_user.set_password(new_password)
        
        try:
            db.session.commit()
            log_action('修改密码', f'用户: {current_user.username}')
            flash('密码修改成功，请重新登录', 'success')
            logout_user()
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash(f'修改失败: {str(e)}', 'danger')
    
    return render_template('change_password.html')
