from functools import wraps
from flask import abort, flash, redirect, url_for, request
from flask_login import current_user
from app.models import SystemLog, WrongAnswer, AnswerDetail
from app import db
from datetime import datetime
import random
import re

def teacher_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role not in ['teacher', 'admin']:
            flash('权限不足', 'danger')
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role != 'student':
            flash('只有学生可以访问', 'danger')
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        if current_user.role != 'admin':
            flash('权限不足', 'danger')
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

def log_action(action, detail=None):
    try:
        log = SystemLog(
            user_id=current_user.id if current_user.is_authenticated else None,
            action=action,
            detail=detail,
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
    except:
        pass

def get_client_ip():
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    return request.remote_addr

def shuffle_questions(questions):
    random.shuffle(questions)
    for i, q in enumerate(questions):
        q.sort_order = i + 1
    return questions

def check_answer(question, student_answer):
    if not student_answer:
        return 0, False
    
    q_type = question.type
    correct_answer = question.correct_answer.strip()
    student_answer = str(student_answer).strip()
    
    if q_type == 'judge':
        correct_normalized = '对' if correct_answer in ['对', '正确', 'True', 'true', '1', '是'] else '错'
        student_normalized = '对' if student_answer in ['对', '正确', 'True', 'true', '1', '是'] else '错'
        is_correct = correct_normalized == student_normalized
    
    elif q_type == 'single':
        is_correct = student_answer.upper() == correct_answer.upper()
    
    elif q_type == 'multiple':
        correct_chars = sorted([c for c in correct_answer.upper() if c.isalpha()])
        student_chars = sorted([c for c in student_answer.upper() if c.isalpha()])
        is_correct = correct_chars == student_chars
    
    elif q_type == 'fill':
        correct_normalized = re.sub(r'\s+', '', correct_answer)
        student_normalized = re.sub(r'\s+', '', student_answer)
        is_correct = correct_normalized == student_normalized
    
    elif q_type == 'essay':
        is_correct = None
    
    else:
        is_correct = student_answer == correct_answer
    
    if is_correct is None:
        return 0, None
    elif is_correct:
        return question.score, True
    else:
        return 0, False

def add_wrong_answer(student_id, question_id, exam_id=None):
    wrong = WrongAnswer.query.filter_by(student_id=student_id, question_id=question_id).first()
    if wrong:
        wrong.wrong_count += 1
        wrong.last_wrong_time = datetime.now()
        wrong.mastered = 0
    else:
        wrong = WrongAnswer(
            student_id=student_id,
            question_id=question_id,
            exam_id=exam_id,
            last_wrong_time=datetime.now()
        )
        db.session.add(wrong)
    db.session.commit()

def calculate_exam_score(record_id):
    from app.models import ExamRecord, AnswerDetail
    
    record = ExamRecord.query.get(record_id)
    if not record:
        return None
    
    details = AnswerDetail.query.filter_by(record_id=record_id).all()
    total_score = 0
    max_score = 0
    correct_count = 0
    
    for detail in details:
        max_score += detail.max_score
        total_score += detail.score
        if detail.is_correct == 1:
            correct_count += 1
            if detail.question and detail.question.type != 'essay':
                db.session.delete(
                    WrongAnswer.query.filter_by(
                        student_id=record.student_id,
                        question_id=detail.question_id
                    ).first()
                )
        elif detail.is_correct == 0 and detail.question and detail.question.type != 'essay':
            add_wrong_answer(record.student_id, detail.question_id, record.exam_id)
    
    record.score = total_score
    record.total_score = max_score
    record.is_pass = 1 if total_score >= record.exam.pass_score else 0
    record.submit_time = datetime.now()
    record.is_submitted = 1
    
    if record.start_time:
        duration = (record.submit_time - record.start_time).total_seconds()
        record.duration = int(duration)
    
    db.session.commit()
    
    return {
        'score': total_score,
        'total_score': max_score,
        'correct_count': correct_count,
        'total_count': len(details),
        'is_pass': record.is_pass
    }

def get_pagination_info(page, total, per_page):
    total_pages = (total + per_page - 1) // per_page
    has_prev = page > 1
    has_next = page < total_pages
    
    return {
        'current_page': page,
        'total_pages': total_pages,
        'total_items': total,
        'per_page': per_page,
        'has_prev': has_prev,
        'has_next': has_next,
        'prev_num': page - 1 if has_prev else None,
        'next_num': page + 1 if has_next else None
    }

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions
