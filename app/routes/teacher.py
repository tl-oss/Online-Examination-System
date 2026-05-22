from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file, abort
from flask_login import login_required, current_user
from app.models import Exam, ExamQuestion, Question, QuestionCategory, ExamRecord, AnswerDetail, User
from app import db
from app.utils.helpers import teacher_required, log_action, get_pagination_info, shuffle_questions, check_answer
from app.utils.excel import import_questions_from_excel, export_questions_to_excel, export_records_to_excel
from datetime import datetime
import json
import os

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/')
@teacher_bp.route('/dashboard')
@login_required
@teacher_required
def dashboard():
    total_exams = Exam.query.count()
    total_questions = Question.query.count()
    total_records = ExamRecord.query.count()
    total_students = User.query.filter_by(role='student').count()
    
    published_exams = Exam.query.filter_by(status='published').count()
    draft_exams = Exam.query.filter_by(status='draft').count()
    ended_exams = Exam.query.filter_by(status='ended').count()
    
    recent_exams = Exam.query\
        .order_by(Exam.created_at.desc()).limit(5).all()
    
    recent_records = ExamRecord.query\
        .order_by(ExamRecord.created_at.desc()).limit(5).all()
    
    pass_rate_data = []
    for exam in recent_exams:
        total = ExamRecord.query.filter_by(exam_id=exam.id, is_submitted=1).count()
        passed = ExamRecord.query.filter_by(exam_id=exam.id, is_submitted=1, is_pass=1).count()
        rate = round(passed / total * 100, 1) if total > 0 else 0
        pass_rate_data.append({'name': exam.title[:15], 'rate': rate})
    
    score_distribution = []
    for exam in recent_exams:
        records = ExamRecord.query.filter_by(exam_id=exam.id, is_submitted=1).all()
        scores = [r.score for r in records]
        if scores:
            avg = round(sum(scores) / len(scores), 1)
            max_s = max(scores)
            min_s = min(scores)
            score_distribution.append({
                'name': exam.title[:10],
                'avg': avg,
                'max': max_s,
                'min': min_s
            })
    
    stats = {
        'total_exams': total_exams,
        'total_questions': total_questions,
        'total_records': total_records,
        'total_students': total_students,
        'published_exams': published_exams,
        'draft_exams': draft_exams,
        'ended_exams': ended_exams
    }
    
    return render_template('teacher/dashboard.html',
                         stats=stats,
                         recent_exams=recent_exams,
                         recent_records=recent_records,
                         pass_rate_data=pass_rate_data,
                         score_distribution=score_distribution)

@teacher_bp.route('/questions')
@login_required
@teacher_required
def questions():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    keyword = request.args.get('keyword', '').strip()
    category_id = request.args.get('category_id', 0, type=int)
    q_type = request.args.get('type', '').strip()
    difficulty = request.args.get('difficulty', '').strip()
    
    query = Question.query
    
    if keyword:
        query = query.filter(Question.question_text.like(f'%{keyword}%'))
    if category_id > 0:
        query = query.filter_by(category_id=category_id)
    if q_type:
        query = query.filter_by(type=q_type)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    
    total = query.count()
    questions = query.order_by(Question.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    categories = QuestionCategory.query.all()
    pagination = get_pagination_info(page, total, per_page)
    
    return render_template('teacher/questions.html',
                         questions=questions.items,
                         categories=categories,
                         pagination=pagination,
                         keyword=keyword,
                         category_id=category_id,
                         q_type=q_type,
                         difficulty=difficulty)

@teacher_bp.route('/questions/add', methods=['GET', 'POST'])
@login_required
@teacher_required
def add_question():
    if request.method == 'POST':
        category_id = request.form.get('category_id', type=int)
        q_type = request.form.get('type', 'single')
        difficulty = request.form.get('difficulty', 'medium')
        question_text = request.form.get('question_text', '').strip()
        correct_answer = request.form.get('correct_answer', '').strip()
        analysis = request.form.get('analysis', '').strip()
        score = request.form.get('score', 2, type=int)
        
        if not all([category_id, question_text, correct_answer]):
            flash('请填写必填项', 'danger')
            categories = QuestionCategory.query.all()
            return render_template('teacher/question_form.html', categories=categories)
        
        options = None
        if q_type in ['single', 'multiple']:
            option_a = request.form.get('option_a', '').strip()
            option_b = request.form.get('option_b', '').strip()
            option_c = request.form.get('option_c', '').strip()
            option_d = request.form.get('option_d', '').strip()
            option_e = request.form.get('option_e', '').strip()
            option_f = request.form.get('option_f', '').strip()
            
            options_dict = {}
            if option_a: options_dict['A'] = option_a
            if option_b: options_dict['B'] = option_b
            if option_c: options_dict['C'] = option_c
            if option_d: options_dict['D'] = option_d
            if option_e: options_dict['E'] = option_e
            if option_f: options_dict['F'] = option_f
            
            if len(options_dict) < 2:
                flash('选择题至少需要2个选项', 'danger')
                categories = QuestionCategory.query.all()
                return render_template('teacher/question_form.html', categories=categories)
            
            options = json.dumps(options_dict, ensure_ascii=False)
        
        question = Question(
            category_id=category_id,
            type=q_type,
            difficulty=difficulty,
            question_text=question_text,
            options=options,
            correct_answer=correct_answer,
            analysis=analysis,
            score=score,
            teacher_id=current_user.id,
            status=1
        )
        
        try:
            db.session.add(question)
            db.session.commit()
            log_action('添加题目', f'题目ID: {question.id}, 类型: {q_type}')
            flash('题目添加成功', 'success')
            return redirect(url_for('teacher.questions'))
        except Exception as e:
            db.session.rollback()
            flash(f'添加失败: {str(e)}', 'danger')
    
    categories = QuestionCategory.query.all()
    return render_template('teacher/question_form.html', categories=categories)

@teacher_bp.route('/questions/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    if question.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    if request.method == 'POST':
        category_id = request.form.get('category_id', type=int)
        q_type = request.form.get('type', 'single')
        difficulty = request.form.get('difficulty', 'medium')
        question_text = request.form.get('question_text', '').strip()
        correct_answer = request.form.get('correct_answer', '').strip()
        analysis = request.form.get('analysis', '').strip()
        score = request.form.get('score', 2, type=int)
        
        if not all([category_id, question_text, correct_answer]):
            flash('请填写必填项', 'danger')
            categories = QuestionCategory.query.all()
            return render_template('teacher/question_form.html', question=question, categories=categories)
        
        options = None
        if q_type in ['single', 'multiple']:
            option_a = request.form.get('option_a', '').strip()
            option_b = request.form.get('option_b', '').strip()
            option_c = request.form.get('option_c', '').strip()
            option_d = request.form.get('option_d', '').strip()
            option_e = request.form.get('option_e', '').strip()
            option_f = request.form.get('option_f', '').strip()
            
            options_dict = {}
            if option_a: options_dict['A'] = option_a
            if option_b: options_dict['B'] = option_b
            if option_c: options_dict['C'] = option_c
            if option_d: options_dict['D'] = option_d
            if option_e: options_dict['E'] = option_e
            if option_f: options_dict['F'] = option_f
            
            if len(options_dict) < 2:
                flash('选择题至少需要2个选项', 'danger')
                categories = QuestionCategory.query.all()
                return render_template('teacher/question_form.html', question=question, categories=categories)
            
            options = json.dumps(options_dict, ensure_ascii=False)
        
        question.category_id = category_id
        question.type = q_type
        question.difficulty = difficulty
        question.question_text = question_text
        question.options = options
        question.correct_answer = correct_answer
        question.analysis = analysis
        question.score = score
        
        try:
            db.session.commit()
            log_action('修改题目', f'题目ID: {question.id}')
            flash('题目修改成功', 'success')
            return redirect(url_for('teacher.questions'))
        except Exception as e:
            db.session.rollback()
            flash(f'修改失败: {str(e)}', 'danger')
    
    categories = QuestionCategory.query.all()
    return render_template('teacher/question_form.html', question=question, categories=categories)

@teacher_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    if question.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    try:
        db.session.delete(question)
        db.session.commit()
        log_action('删除题目', f'题目ID: {question_id}')
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@teacher_bp.route('/questions/import', methods=['POST'])
@login_required
@teacher_required
def import_questions():
    if 'file' not in request.files:
        flash('请选择要上传的文件', 'danger')
        return redirect(url_for('teacher.questions'))
    
    file = request.files['file']
    if file.filename == '':
        flash('请选择要上传的文件', 'danger')
        return redirect(url_for('teacher.questions'))
    
    if file:
        success, message = import_questions_from_excel(file, current_user.id)
        if success:
            log_action('导入题目', message)
            flash(message, 'success')
        else:
            flash(message, 'danger')
    
    return redirect(url_for('teacher.questions'))

@teacher_bp.route('/questions/export')
@login_required
@teacher_required
def export_questions():
    category_id = request.args.get('category_id', 0, type=int)
    q_type = request.args.get('type', '').strip()
    difficulty = request.args.get('difficulty', '').strip()
    
    query = Question.query
    if category_id > 0:
        query = query.filter_by(category_id=category_id)
    if q_type:
        query = query.filter_by(type=q_type)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    
    questions = query.all()
    output = export_questions_to_excel(questions)
    
    filename = f'题库导出_{datetime.now().strftime("%Y%m%d%H%M%S")}.xlsx'
    log_action('导出题库', f'共{len(questions)}道题目')
    
    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@teacher_bp.route('/categories')
@login_required
@teacher_required
def categories():
    categories = QuestionCategory.query.order_by(QuestionCategory.sort_order).all()
    return render_template('teacher/categories.html', categories=categories)

@teacher_bp.route('/categories/add', methods=['POST'])
@login_required
@teacher_required
def add_category():
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    sort_order = request.form.get('sort_order', 0, type=int)
    
    if not name:
        return jsonify({'success': False, 'message': '请输入分类名称'})
    
    if QuestionCategory.query.filter_by(name=name).first():
        return jsonify({'success': False, 'message': '分类名称已存在'})
    
    category = QuestionCategory(name=name, description=description, sort_order=sort_order)
    
    try:
        db.session.add(category)
        db.session.commit()
        log_action('添加分类', f'分类: {name}')
        return jsonify({'success': True, 'message': '添加成功', 'category': category.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'})

@teacher_bp.route('/categories/<int:category_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_category(category_id):
    category = QuestionCategory.query.get_or_404(category_id)
    
    if Question.query.filter_by(category_id=category_id).count() > 0:
        return jsonify({'success': False, 'message': '该分类下有题目，无法删除'})
    
    try:
        db.session.delete(category)
        db.session.commit()
        log_action('删除分类', f'分类ID: {category_id}')
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@teacher_bp.route('/exams')
@login_required
@teacher_required
def exams():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()
    
    query = Exam.query
    
    if keyword:
        query = query.filter(Exam.title.like(f'%{keyword}%'))
    if status:
        query = query.filter_by(status=status)
    
    total = query.count()
    exams = query.order_by(Exam.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    pagination = get_pagination_info(page, total, per_page)
    
    return render_template('teacher/exams.html',
                         exams=exams.items,
                         pagination=pagination,
                         keyword=keyword,
                         status=status)

@teacher_bp.route('/exams/add', methods=['GET', 'POST'])
@login_required
@teacher_required
def add_exam():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        total_score = request.form.get('total_score', 100, type=int)
        pass_score = request.form.get('pass_score', 60, type=int)
        duration = request.form.get('duration', 60, type=int)
        start_time = request.form.get('start_time', '')
        end_time = request.form.get('end_time', '')
        random_order = 1 if request.form.get('random_order') else 0
        show_answer = 1 if request.form.get('show_answer') else 0
        allow_retake = 1 if request.form.get('allow_retake') else 0
        anti_cheat = 1 if request.form.get('anti_cheat') else 0
        
        if not title:
            flash('请输入考试标题', 'danger')
            return render_template('teacher/exam_form.html')
        
        exam = Exam(
            title=title,
            description=description,
            teacher_id=current_user.id,
            total_score=total_score,
            pass_score=pass_score,
            duration=duration,
            random_order=random_order,
            show_answer=show_answer,
            allow_retake=allow_retake,
            anti_cheat=anti_cheat,
            status='draft'
        )
        
        if start_time:
            exam.start_time = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
        if end_time:
            exam.end_time = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')
        
        try:
            db.session.add(exam)
            db.session.commit()
            log_action('创建考试', f'考试: {title}, ID: {exam.id}')
            flash('考试创建成功', 'success')
            return redirect(url_for('teacher.edit_exam_questions', exam_id=exam.id))
        except Exception as e:
            db.session.rollback()
            flash(f'创建失败: {str(e)}', 'danger')
    
    return render_template('teacher/exam_form.html')

@teacher_bp.route('/exams/<int:exam_id>/edit', methods=['GET', 'POST'])
@login_required
@teacher_required
def edit_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        total_score = request.form.get('total_score', 100, type=int)
        pass_score = request.form.get('pass_score', 60, type=int)
        duration = request.form.get('duration', 60, type=int)
        start_time = request.form.get('start_time', '')
        end_time = request.form.get('end_time', '')
        random_order = 1 if request.form.get('random_order') else 0
        show_answer = 1 if request.form.get('show_answer') else 0
        allow_retake = 1 if request.form.get('allow_retake') else 0
        anti_cheat = 1 if request.form.get('anti_cheat') else 0
        status = request.form.get('status', 'draft')
        
        if not title:
            flash('请输入考试标题', 'danger')
            return render_template('teacher/exam_form.html', exam=exam)
        
        exam.title = title
        exam.description = description
        exam.total_score = total_score
        exam.pass_score = pass_score
        exam.duration = duration
        exam.random_order = random_order
        exam.show_answer = show_answer
        exam.allow_retake = allow_retake
        exam.anti_cheat = anti_cheat
        exam.status = status
        
        if start_time:
            exam.start_time = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
        else:
            exam.start_time = None
        if end_time:
            exam.end_time = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')
        else:
            exam.end_time = None
        
        try:
            db.session.commit()
            log_action('修改考试', f'考试ID: {exam_id}')
            flash('考试修改成功', 'success')
            return redirect(url_for('teacher.exams'))
        except Exception as e:
            db.session.rollback()
            flash(f'修改失败: {str(e)}', 'danger')
    
    return render_template('teacher/exam_form.html', exam=exam)

@teacher_bp.route('/exams/<int:exam_id>/questions')
@login_required
@teacher_required
def edit_exam_questions(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id)\
        .order_by(ExamQuestion.sort_order).all()
    
    selected_ids = [eq.question_id for eq in exam_questions]
    
    categories = QuestionCategory.query.all()
    questions = Question.query.filter_by(status=1)\
        .order_by(Question.created_at.desc()).all()
    
    available_questions = [q for q in questions if q.id not in selected_ids]
    
    total_score = sum(eq.score for eq in exam_questions)
    exam.question_count = len(exam_questions)
    exam.total_score = total_score
    db.session.commit()
    
    return render_template('teacher/exam_questions.html',
                         exam=exam,
                         exam_questions=exam_questions,
                         available_questions=available_questions,
                         categories=categories)

@teacher_bp.route('/exams/<int:exam_id>/add-question', methods=['POST'])
@login_required
@teacher_required
def add_exam_question(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    question_id = request.form.get('question_id', type=int)
    score = request.form.get('score', type=int)
    
    if not question_id:
        return jsonify({'success': False, 'message': '请选择题目'})
    
    if ExamQuestion.query.filter_by(exam_id=exam_id, question_id=question_id).first():
        return jsonify({'success': False, 'message': '该题目已在试卷中'})
    
    question = Question.query.get(question_id)
    if not question:
        return jsonify({'success': False, 'message': '题目不存在'})
    
    if not score:
        score = question.score
    
    max_sort = db.session.query(db.func.max(ExamQuestion.sort_order))\
        .filter_by(exam_id=exam_id).scalar() or 0
    
    exam_question = ExamQuestion(
        exam_id=exam_id,
        question_id=question_id,
        sort_order=max_sort + 1,
        score=score
    )
    
    try:
        db.session.add(exam_question)
        db.session.commit()
        
        total = db.session.query(db.func.sum(ExamQuestion.score))\
            .filter_by(exam_id=exam_id).scalar() or 0
        count = ExamQuestion.query.filter_by(exam_id=exam_id).count()
        exam.total_score = total
        exam.question_count = count
        db.session.commit()
        
        log_action('添加考试题目', f'考试ID: {exam_id}, 题目ID: {question_id}')
        return jsonify({
            'success': True,
            'message': '添加成功',
            'total_score': total,
            'question_count': count
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'})

@teacher_bp.route('/exams/<int:exam_id>/remove-question/<int:eq_id>', methods=['POST'])
@login_required
@teacher_required
def remove_exam_question(exam_id, eq_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    exam_question = ExamQuestion.query.get_or_404(eq_id)
    
    try:
        db.session.delete(exam_question)
        db.session.commit()
        
        total = db.session.query(db.func.sum(ExamQuestion.score))\
            .filter_by(exam_id=exam_id).scalar() or 0
        count = ExamQuestion.query.filter_by(exam_id=exam_id).count()
        exam.total_score = total
        exam.question_count = count
        db.session.commit()
        
        log_action('移除考试题目', f'考试ID: {exam_id}, 关联ID: {eq_id}')
        return jsonify({
            'success': True,
            'message': '移除成功',
            'total_score': total,
            'question_count': count
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'移除失败: {str(e)}'})

@teacher_bp.route('/exams/<int:exam_id>/publish', methods=['POST'])
@login_required
@teacher_required
def publish_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    if exam.question_count == 0:
        return jsonify({'success': False, 'message': '请先添加题目'})
    
    try:
        exam.status = 'published'
        db.session.commit()
        log_action('发布考试', f'考试ID: {exam_id}, 标题: {exam.title}')
        return jsonify({'success': True, 'message': '发布成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'发布失败: {str(e)}'})

@teacher_bp.route('/exams/<int:exam_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    try:
        db.session.delete(exam)
        db.session.commit()
        log_action('删除考试', f'考试ID: {exam_id}, 标题: {exam.title}')
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@teacher_bp.route('/records')
@login_required
@teacher_required
def records():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    exam_id = request.args.get('exam_id', 0, type=int)
    keyword = request.args.get('keyword', '').strip()
    class_name = request.args.get('class_name', '').strip()
    
    query = ExamRecord.query.join(Exam).join(User).filter(Exam.teacher_id == current_user.id)
    
    if exam_id > 0:
        query = query.filter(ExamRecord.exam_id == exam_id)
    if keyword:
        query = query.filter(db.or_(
            User.real_name.like(f'%{keyword}%'),
            User.student_no.like(f'%{keyword}%'),
            Exam.title.like(f'%{keyword}%')
        ))
    if class_name:
        query = query.filter(User.class_name == class_name)
    
    total = query.count()
    records = query.order_by(ExamRecord.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    pagination = get_pagination_info(page, total, per_page)
    
    exams = Exam.query.order_by(Exam.created_at.desc()).all()
    
    classes = db.session.query(User.class_name).distinct()\
        .filter(User.role == 'student', User.class_name.isnot(None)).all()
    class_list = [c[0] for c in classes if c[0]]
    
    return render_template('teacher/records.html',
                         records=records.items,
                         pagination=pagination,
                         exams=exams,
                         class_list=class_list,
                         exam_id=exam_id,
                         keyword=keyword,
                         class_name=class_name)

@teacher_bp.route('/records/<int:record_id>')
@login_required
@teacher_required
def view_record(record_id):
    record = ExamRecord.query.get_or_404(record_id)
    if record.exam.teacher_id != current_user.id and current_user.role != 'admin':
        abort(403)
    
    details = AnswerDetail.query.filter_by(record_id=record_id)\
        .join(ExamQuestion, ExamQuestion.question_id == AnswerDetail.question_id)\
        .filter(ExamQuestion.exam_id == record.exam_id)\
        .order_by(ExamQuestion.sort_order).all()
    
    return render_template('teacher/record_detail.html', record=record, details=details)

@teacher_bp.route('/records/export')
@login_required
@teacher_required
def export_records():
    exam_id = request.args.get('exam_id', 0, type=int)
    
    query = ExamRecord.query.join(Exam).filter(Exam.teacher_id == current_user.id)
    if exam_id > 0:
        query = query.filter(ExamRecord.exam_id == exam_id)
    
    records = query.order_by(ExamRecord.created_at.desc()).all()
    output = export_records_to_excel(records)
    
    filename = f'成绩导出_{datetime.now().strftime("%Y%m%d%H%M%S")}.xlsx'
    log_action('导出成绩', f'共{len(records)}条记录')
    
    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@teacher_bp.route('/statistics')
@login_required
@teacher_required
def statistics():
    exams = Exam.query.filter_by(status='published').all()
    
    exam_stats = []
    for exam in exams:
        records = ExamRecord.query.filter_by(exam_id=exam.id, is_submitted=1).all()
        if records:
            scores = [r.score for r in records]
            total = len(records)
            passed = sum(1 for r in records if r.is_pass)
            avg_score = round(sum(scores) / total, 1)
            max_score = max(scores)
            min_score = min(scores)
            pass_rate = round(passed / total * 100, 1)
            
            score_ranges = {
                '0-59': sum(1 for s in scores if s < 60),
                '60-69': sum(1 for s in scores if 60 <= s < 70),
                '70-79': sum(1 for s in scores if 70 <= s < 80),
                '80-89': sum(1 for s in scores if 80 <= s < 90),
                '90-100': sum(1 for s in scores if s >= 90)
            }
            
            exam_stats.append({
                'exam': exam,
                'total': total,
                'passed': passed,
                'avg_score': avg_score,
                'max_score': max_score,
                'min_score': min_score,
                'pass_rate': pass_rate,
                'score_ranges': score_ranges
            })
    
    all_records = ExamRecord.query.join(Exam)\
        .filter(Exam.teacher_id == current_user.id, ExamRecord.is_submitted == 1).all()
    
    if all_records:
        overall_scores = [r.score for r in all_records]
        overall_avg = round(sum(overall_scores) / len(overall_scores), 1)
        overall_pass = sum(1 for r in all_records if r.is_pass)
        overall_pass_rate = round(overall_pass / len(all_records) * 100, 1)
    else:
        overall_avg = 0
        overall_pass = 0
        overall_pass_rate = 0
    
    total_students = User.query.filter_by(role='student').count()
    active_students = len(set(r.student_id for r in all_records))
    
    return render_template('teacher/statistics.html',
                         exam_stats=exam_stats,
                         overall_avg=overall_avg,
                         overall_pass_rate=overall_pass_rate,
                         total_students=total_students,
                         active_students=active_students)
