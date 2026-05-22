from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, abort
from flask_login import login_required, current_user
from app.models import Exam, ExamQuestion, ExamRecord, AnswerDetail, Question, WrongAnswer
from app import db
from app.utils.helpers import student_required, log_action, get_pagination_info, check_answer, calculate_exam_score, get_client_ip
from datetime import datetime
import random

student_bp = Blueprint('student', __name__)

@student_bp.route('/')
@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    total_exams = Exam.query.filter_by(status='published').count()
    my_records = ExamRecord.query.filter_by(student_id=current_user.id, is_submitted=1).all()
    total_taken = len(my_records)
    passed_count = sum(1 for r in my_records if r.is_pass)
    avg_score = round(sum(r.score for r in my_records) / total_taken, 1) if total_taken > 0 else 0
    
    available_exams = Exam.query.filter_by(status='published')\
        .filter(Exam.start_time <= datetime.now())\
        .filter((Exam.end_time >= datetime.now()) | (Exam.end_time.is_(None)))\
        .order_by(Exam.created_at.desc()).limit(5).all()
    
    recent_records = ExamRecord.query.filter_by(student_id=current_user.id, is_submitted=1)\
        .order_by(ExamRecord.created_at.desc()).limit(5).all()
    
    wrong_count = WrongAnswer.query.filter_by(student_id=current_user.id, mastered=0).count()
    
    stats = {
        'total_exams': total_exams,
        'total_taken': total_taken,
        'passed_count': passed_count,
        'avg_score': avg_score,
        'wrong_count': wrong_count,
        'pass_rate': round(passed_count / total_taken * 100, 1) if total_taken > 0 else 0
    }
    
    recent_scores = []
    for record in recent_records:
        recent_scores.append({
            'name': record.exam.title[:10] if record.exam else '未知',
            'score': record.score,
            'total': record.total_score
        })
    
    return render_template('student/dashboard.html',
                         stats=stats,
                         available_exams=available_exams,
                         recent_records=recent_records,
                         recent_scores=recent_scores)

@student_bp.route('/exams')
@login_required
@student_required
def exams():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    keyword = request.args.get('keyword', '').strip()
    status_filter = request.args.get('status', 'available').strip()
    
    query = Exam.query.filter_by(status='published')
    
    if keyword:
        query = query.filter(Exam.title.like(f'%{keyword}%'))
    
    now = datetime.now()
    if status_filter == 'available':
        query = query.filter(Exam.start_time <= now)\
            .filter((Exam.end_time >= now) | (Exam.end_time.is_(None)))
    elif status_filter == 'upcoming':
        query = query.filter(Exam.start_time > now)
    elif status_filter == 'ended':
        query = query.filter((Exam.end_time < now) & (Exam.end_time.isnot(None)))
    
    total = query.count()
    exams = query.order_by(Exam.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    pagination = get_pagination_info(page, total, per_page)
    
    taken_exam_ids = []
    records = ExamRecord.query.filter_by(student_id=current_user.id).all()
    for r in records:
        if r.is_submitted and not r.exam.allow_retake:
            taken_exam_ids.append(r.exam_id)
    
    exam_statuses = {}
    for exam in exams.items:
        exam_status = exam.get_status_name()
        can_take = True
        if exam.id in taken_exam_ids:
            can_take = False
        if exam_status in ['未开始', '已结束']:
            can_take = False
        exam_statuses[exam.id] = {
            'status': exam_status,
            'can_take': can_take
        }
    
    return render_template('student/exams.html',
                         exams=exams.items,
                         pagination=pagination,
                         keyword=keyword,
                         status_filter=status_filter,
                         exam_statuses=exam_statuses)

@student_bp.route('/exams/<int:exam_id>/info')
@login_required
@student_required
def exam_info(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.status != 'published':
        flash('该考试尚未发布', 'danger')
        return redirect(url_for('student.exams'))
    
    now = datetime.now()
    if exam.start_time and now < exam.start_time:
        flash('考试尚未开始', 'warning')
        return redirect(url_for('student.exams'))
    if exam.end_time and now > exam.end_time:
        flash('考试已结束', 'danger')
        return redirect(url_for('student.exams'))
    
    existing_record = ExamRecord.query.filter_by(
        exam_id=exam_id,
        student_id=current_user.id
    ).first()
    
    if existing_record:
        if existing_record.is_submitted:
            if not exam.allow_retake:
                flash('您已参加过此考试，且不允许重考', 'warning')
                return redirect(url_for('student.exams'))
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id)\
        .order_by(ExamQuestion.sort_order).all()
    
    question_count = len(exam_questions)
    total_score = sum(eq.score for eq in exam_questions)
    
    return render_template('student/exam_info.html',
                         exam=exam,
                         question_count=question_count,
                         total_score=total_score)

@student_bp.route('/exams/<int:exam_id>/start', methods=['POST'])
@login_required
@student_required
def start_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    
    if exam.status != 'published':
        return jsonify({'success': False, 'message': '该考试尚未发布'})
    
    now = datetime.now()
    if exam.start_time and now < exam.start_time:
        return jsonify({'success': False, 'message': '考试尚未开始'})
    if exam.end_time and now > exam.end_time:
        return jsonify({'success': False, 'message': '考试已结束'})
    
    existing_record = ExamRecord.query.filter_by(
        exam_id=exam_id,
        student_id=current_user.id
    ).first()
    
    if existing_record:
        if existing_record.is_submitted:
            if not exam.allow_retake:
                return jsonify({'success': False, 'message': '您已参加过此考试，且不允许重考'})
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).all()
    if not exam_questions:
        return jsonify({'success': False, 'message': '该考试没有题目'})
    
    if exam.random_order:
        random.shuffle(exam_questions)
        for i, eq in enumerate(exam_questions):
            eq.sort_order = i + 1
        db.session.commit()
    
    record = ExamRecord(
        exam_id=exam_id,
        student_id=current_user.id,
        start_time=now,
        total_score=sum(eq.score for eq in exam_questions),
        ip_address=get_client_ip(),
        user_agent=request.user_agent.string
    )
    db.session.add(record)
    db.session.commit()
    
    for eq in exam_questions:
        detail = AnswerDetail(
            record_id=record.id,
            question_id=eq.question_id,
            correct_answer=eq.question.correct_answer,
            max_score=eq.score,
            is_correct=0
        )
        db.session.add(detail)
    db.session.commit()
    
    session['current_exam_record_id'] = record.id
    session['exam_start_time'] = now.timestamp()
    session['exam_duration'] = exam.duration * 60
    
    log_action('开始考试', f'考试: {exam.title}, 记录ID: {record.id}')
    
    return jsonify({'success': True, 'redirect_url': url_for('student.take_exam', exam_id=exam_id)})

@student_bp.route('/exams/<int:exam_id>/take')
@login_required
@student_required
def take_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    
    record_id = session.get('current_exam_record_id')
    if not record_id:
        flash('请先开始考试', 'warning')
        return redirect(url_for('student.exam_info', exam_id=exam_id))
    
    record = ExamRecord.query.get(record_id)
    if not record or record.exam_id != exam_id or record.student_id != current_user.id:
        flash('无效的考试记录', 'danger')
        return redirect(url_for('student.exams'))
    
    if record.is_submitted:
        flash('考试已提交', 'info')
        return redirect(url_for('student.record_detail', record_id=record_id))
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id)\
        .order_by(ExamQuestion.sort_order).all()
    
    questions_data = []
    for eq in exam_questions:
        q = eq.question
        options = q.get_options_dict()
        questions_data.append({
            'eq_id': eq.id,
            'question_id': q.id,
            'type': q.type,
            'type_name': q.get_type_name(),
            'text': q.question_text,
            'options': options,
            'score': eq.score,
            'analysis': q.analysis if exam.show_answer else ''
        })
    
    answered = {}
    details = AnswerDetail.query.filter_by(record_id=record_id).all()
    for d in details:
        answered[d.question_id] = d.student_answer
    
    remaining_time = exam.duration * 60
    if session.get('exam_start_time'):
        elapsed = datetime.now().timestamp() - session['exam_start_time']
        remaining_time = max(0, int(exam.duration * 60 - elapsed))
    
    return render_template('student/take_exam.html',
                         exam=exam,
                         record=record,
                         questions=questions_data,
                         answered=answered,
                         remaining_time=remaining_time,
                         anti_cheat=exam.anti_cheat)

@student_bp.route('/exams/<int:exam_id>/save-answer', methods=['POST'])
@login_required
@student_required
def save_answer(exam_id):
    record_id = session.get('current_exam_record_id')
    if not record_id:
        return jsonify({'success': False, 'message': '考试已过期，请重新开始'})
    
    record = ExamRecord.query.get(record_id)
    if not record or record.is_submitted:
        return jsonify({'success': False, 'message': '考试已提交'})
    
    question_id = request.form.get('question_id', type=int)
    answer = request.form.get('answer', '')
    
    if not question_id:
        return jsonify({'success': False, 'message': '参数错误'})
    
    detail = AnswerDetail.query.filter_by(
        record_id=record_id,
        question_id=question_id
    ).first()
    
    if not detail:
        return jsonify({'success': False, 'message': '题目不存在'})
    
    detail.student_answer = answer
    db.session.commit()
    
    return jsonify({'success': True, 'message': '答案已保存'})

@student_bp.route('/exams/<int:exam_id>/report-cheat', methods=['POST'])
@login_required
@student_required
def report_cheat(exam_id):
    record_id = session.get('current_exam_record_id')
    if not record_id:
        return jsonify({'success': False})
    
    record = ExamRecord.query.get(record_id)
    if not record or record.is_submitted:
        return jsonify({'success': False})
    
    cheat_type = request.form.get('type', '')
    
    record.cheat_count += 1
    db.session.commit()
    
    log_action('检测到作弊行为', f'考试ID: {exam_id}, 记录ID: {record_id}, 类型: {cheat_type}, 次数: {record.cheat_count}')
    
    if record.cheat_count >= 5:
        return jsonify({'success': True, 'force_submit': True, 'message': '作弊次数过多，考试已强制提交'})
    
    return jsonify({'success': True, 'force_submit': False})

@student_bp.route('/exams/<int:exam_id>/submit', methods=['POST'])
@login_required
@student_required
def submit_exam(exam_id):
    record_id = session.get('current_exam_record_id')
    if not record_id:
        return jsonify({'success': False, 'message': '考试已过期，请重新开始'})
    
    record = ExamRecord.query.get(record_id)
    if not record or record.is_submitted:
        return jsonify({'success': False, 'message': '考试已提交'})
    
    details = AnswerDetail.query.filter_by(record_id=record_id).all()
    
    unanswered = sum(1 for d in details if not d.student_answer)
    if unanswered > 0:
        force = request.form.get('force', 'false') == 'true'
        if not force:
            return jsonify({
                'success': False,
                'confirm': True,
                'message': f'您还有 {unanswered} 道题未作答，确定要提交吗？'
            })
    
    for detail in details:
        question = detail.question
        if question and detail.student_answer:
            score, is_correct = check_answer(question, detail.student_answer)
            detail.score = score
            if is_correct is not None:
                detail.is_correct = 1 if is_correct else 0
    
    db.session.commit()
    
    result = calculate_exam_score(record_id)
    
    session.pop('current_exam_record_id', None)
    session.pop('exam_start_time', None)
    session.pop('exam_duration', None)
    
    log_action('提交考试', f'考试ID: {exam_id}, 记录ID: {record_id}, 得分: {result["score"]}')
    
    return jsonify({
        'success': True,
        'redirect_url': url_for('student.record_detail', record_id=record_id),
        'result': result
    })

@student_bp.route('/exams/<int:exam_id>/auto-submit', methods=['POST'])
@login_required
@student_required
def auto_submit_exam(exam_id):
    record_id = session.get('current_exam_record_id')
    if not record_id:
        return jsonify({'success': False})
    
    record = ExamRecord.query.get(record_id)
    if not record or record.is_submitted:
        return jsonify({'success': False})
    
    details = AnswerDetail.query.filter_by(record_id=record_id).all()
    
    for detail in details:
        question = detail.question
        if question and detail.student_answer:
            score, is_correct = check_answer(question, detail.student_answer)
            detail.score = score
            if is_correct is not None:
                detail.is_correct = 1 if is_correct else 0
    
    db.session.commit()
    
    result = calculate_exam_score(record_id)
    
    session.pop('current_exam_record_id', None)
    session.pop('exam_start_time', None)
    session.pop('exam_duration', None)
    
    log_action('自动提交考试', f'考试ID: {exam_id}, 记录ID: {record_id}, 得分: {result["score"]}')
    
    return jsonify({
        'success': True,
        'redirect_url': url_for('student.record_detail', record_id=record_id)
    })

@student_bp.route('/records')
@login_required
@student_required
def records():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    exam_id = request.args.get('exam_id', 0, type=int)
    
    query = ExamRecord.query.filter_by(student_id=current_user.id, is_submitted=1)
    
    if exam_id > 0:
        query = query.filter_by(exam_id=exam_id)
    
    total = query.count()
    records = query.order_by(ExamRecord.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    pagination = get_pagination_info(page, total, per_page)
    
    exams = Exam.query.join(ExamRecord)\
        .filter(ExamRecord.student_id == current_user.id, ExamRecord.is_submitted == 1)\
        .distinct().all()
    
    return render_template('student/records.html',
                         records=records.items,
                         pagination=pagination,
                         exams=exams,
                         exam_id=exam_id)

@student_bp.route('/records/<int:record_id>')
@login_required
@student_required
def record_detail(record_id):
    record = ExamRecord.query.get_or_404(record_id)
    
    if record.student_id != current_user.id:
        abort(403)
    
    details = AnswerDetail.query.filter_by(record_id=record_id)\
        .join(ExamQuestion, ExamQuestion.question_id == AnswerDetail.question_id)\
        .filter(ExamQuestion.exam_id == record.exam_id)\
        .order_by(ExamQuestion.sort_order).all()
    
    correct_count = sum(1 for d in details if d.is_correct == 1)
    wrong_count = sum(1 for d in details if d.is_correct == 0)
    
    stats = {
        'correct': correct_count,
        'wrong': wrong_count,
        'total': len(details),
        'accuracy': round(correct_count / len(details) * 100, 1) if details else 0
    }
    
    return render_template('student/record_detail.html',
                         record=record,
                         details=details,
                         stats=stats)

@student_bp.route('/wrong-answers')
@login_required
@student_required
def wrong_answers():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    category_id = request.args.get('category_id', 0, type=int)
    mastered = request.args.get('mastered', 0, type=int)
    
    query = WrongAnswer.query.filter_by(student_id=current_user.id, mastered=mastered)
    
    if category_id > 0:
        query = query.join(Question).filter(Question.category_id == category_id)
    
    total = query.count()
    wrong_answers = query.order_by(WrongAnswer.last_wrong_time.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    pagination = get_pagination_info(page, total, per_page)
    
    from app.models import QuestionCategory
    categories = QuestionCategory.query.all()
    
    return render_template('student/wrong_answers.html',
                         wrong_answers=wrong_answers.items,
                         pagination=pagination,
                         categories=categories,
                         category_id=category_id,
                         mastered=mastered)

@student_bp.route('/wrong-answers/<int:wrong_id>/practice')
@login_required
@student_required
def practice_wrong(wrong_id):
    wrong = WrongAnswer.query.get_or_404(wrong_id)
    
    if wrong.student_id != current_user.id:
        abort(403)
    
    question = wrong.question
    if not question:
        flash('题目不存在', 'danger')
        return redirect(url_for('student.wrong_answers'))
    
    return render_template('student/practice_wrong.html', wrong=wrong, question=question)

@student_bp.route('/wrong-answers/<int:wrong_id>/check', methods=['POST'])
@login_required
@student_required
def check_wrong_answer(wrong_id):
    wrong = WrongAnswer.query.get_or_404(wrong_id)
    
    if wrong.student_id != current_user.id:
        return jsonify({'success': False, 'message': '权限错误'})
    
    answer = request.form.get('answer', '')
    question = wrong.question
    
    if not question:
        return jsonify({'success': False, 'message': '题目不存在'})
    
    score, is_correct = check_answer(question, answer)
    
    if is_correct:
        wrong.mastered = 1
        db.session.commit()
    
    return jsonify({
        'success': True,
        'is_correct': is_correct,
        'correct_answer': question.correct_answer,
        'analysis': question.analysis
    })

@student_bp.route('/wrong-answers/<int:wrong_id>/delete', methods=['POST'])
@login_required
@student_required
def delete_wrong_answer(wrong_id):
    wrong = WrongAnswer.query.get_or_404(wrong_id)
    
    if wrong.student_id != current_user.id:
        return jsonify({'success': False, 'message': '权限错误'})
    
    try:
        db.session.delete(wrong)
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@student_bp.route('/statistics')
@login_required
@student_required
def statistics():
    records = ExamRecord.query.filter_by(student_id=current_user.id, is_submitted=1).all()
    
    total_exams = len(records)
    passed = sum(1 for r in records if r.is_pass)
    avg_score = round(sum(r.score for r in records) / total_exams, 1) if total_exams > 0 else 0
    total_score = sum(r.score for r in records)
    max_score = max(r.score for r in records) if records else 0
    min_score = min(r.score for r in records) if records else 0
    
    exam_data = []
    for record in records:
        exam_data.append({
            'name': record.exam.title[:8] if record.exam else '未知',
            'score': record.score,
            'total': record.total_score
        })
    
    subject_stats = {}
    for record in records:
        if record.exam and record.exam.category:
            cat_name = record.exam.category.name
            if cat_name not in subject_stats:
                subject_stats[cat_name] = {'total': 0, 'passed': 0, 'scores': []}
            subject_stats[cat_name]['total'] += 1
            if record.is_pass:
                subject_stats[cat_name]['passed'] += 1
            subject_stats[cat_name]['scores'].append(record.score)
    
    subject_data = []
    for name, data in subject_stats.items():
        subject_data.append({
            'name': name,
            'avg': round(sum(data['scores']) / len(data['scores']), 1),
            'pass_rate': round(data['passed'] / data['total'] * 100, 1)
        })
    
    score_ranges = {
        '0-59': sum(1 for r in records if r.score < 60),
        '60-69': sum(1 for r in records if 60 <= r.score < 70),
        '70-79': sum(1 for r in records if 70 <= r.score < 80),
        '80-89': sum(1 for r in records if 80 <= r.score < 90),
        '90-100': sum(1 for r in records if r.score >= 90)
    }
    
    wrong_count = WrongAnswer.query.filter_by(student_id=current_user.id, mastered=0).count()
    mastered_count = WrongAnswer.query.filter_by(student_id=current_user.id, mastered=1).count()
    
    return render_template('student/statistics.html',
                         total_exams=total_exams,
                         passed=passed,
                         avg_score=avg_score,
                         total_score=total_score,
                         max_score=max_score,
                         min_score=min_score,
                         pass_rate=round(passed / total_exams * 100, 1) if total_exams > 0 else 0,
                         exam_data=exam_data,
                         subject_data=subject_data,
                         score_ranges=score_ranges,
                         wrong_count=wrong_count,
                         mastered_count=mastered_count)
