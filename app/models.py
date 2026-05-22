from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
import json

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.Enum('student', 'teacher', 'admin'), default='student', nullable=False)
    student_no = db.Column(db.String(30), unique=True)
    class_name = db.Column(db.String(50))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    avatar = db.Column(db.String(255), default='/static/img/default-avatar.png')
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def is_active(self):
        return self.status == 1
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'real_name': self.real_name,
            'role': self.role,
            'student_no': self.student_no,
            'class_name': self.class_name,
            'email': self.email,
            'status': self.status
        }

class QuestionCategory(db.Model):
    __tablename__ = 'question_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    parent_id = db.Column(db.Integer, default=0)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    questions = db.relationship('Question', backref='category', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'sort_order': self.sort_order,
            'question_count': len(self.questions)
        }

class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('question_categories.id'), nullable=False)
    type = db.Column(db.Enum('single', 'multiple', 'judge', 'fill', 'essay'), default='single', nullable=False)
    difficulty = db.Column(db.Enum('easy', 'medium', 'hard'), default='medium', nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    options = db.Column(db.JSON)
    correct_answer = db.Column(db.Text, nullable=False)
    analysis = db.Column(db.Text)
    score = db.Column(db.Integer, default=2)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.SmallInteger, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    teacher = db.relationship('User', backref='questions', foreign_keys=[teacher_id])
    exam_questions = db.relationship('ExamQuestion', backref='question', lazy=True, cascade='all, delete-orphan')
    
    def get_options_dict(self):
        if isinstance(self.options, str):
            try:
                return json.loads(self.options)
            except:
                return {}
        return self.options or {}
    
    def to_dict(self):
        return {
            'id': self.id,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else '',
            'type': self.type,
            'type_name': self.get_type_name(),
            'difficulty': self.difficulty,
            'difficulty_name': self.get_difficulty_name(),
            'question_text': self.question_text,
            'options': self.get_options_dict(),
            'correct_answer': self.correct_answer,
            'analysis': self.analysis,
            'score': self.score,
            'teacher_name': self.teacher.real_name if self.teacher else '',
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
    
    def get_type_name(self):
        type_names = {
            'single': '单选题',
            'multiple': '多选题',
            'judge': '判断题',
            'fill': '填空题',
            'essay': '问答题'
        }
        return type_names.get(self.type, '未知')
    
    def get_difficulty_name(self):
        difficulty_names = {
            'easy': '简单',
            'medium': '中等',
            'hard': '困难'
        }
        return difficulty_names.get(self.difficulty, '未知')

class Exam(db.Model):
    __tablename__ = 'exams'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category_id = db.Column(db.Integer, db.ForeignKey('question_categories.id'))
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total_score = db.Column(db.Integer, default=100)
    pass_score = db.Column(db.Integer, default=60)
    duration = db.Column(db.Integer, default=60, nullable=False)
    start_time = db.Column(db.DateTime)
    end_time = db.Column(db.DateTime)
    question_count = db.Column(db.Integer, default=0)
    random_order = db.Column(db.SmallInteger, default=1)
    show_answer = db.Column(db.SmallInteger, default=0)
    allow_retake = db.Column(db.SmallInteger, default=0)
    anti_cheat = db.Column(db.SmallInteger, default=1)
    status = db.Column(db.Enum('draft', 'published', 'ended'), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    teacher = db.relationship('User', backref='exams', foreign_keys=[teacher_id])
    exam_questions = db.relationship('ExamQuestion', backref='exam', lazy=True, cascade='all, delete-orphan')
    records = db.relationship('ExamRecord', backref='exam', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'total_score': self.total_score,
            'pass_score': self.pass_score,
            'duration': self.duration,
            'start_time': self.start_time.strftime('%Y-%m-%d %H:%M:%S') if self.start_time else '',
            'end_time': self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else '',
            'question_count': self.question_count,
            'status': self.status,
            'status_name': self.get_status_name(),
            'teacher_name': self.teacher.real_name if self.teacher else '',
            'allow_retake': self.allow_retake,
            'show_answer': self.show_answer,
            'anti_cheat': self.anti_cheat,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
    
    def get_status_name(self):
        now = datetime.now()
        if self.status == 'draft':
            return '草稿'
        elif self.status == 'ended':
            return '已结束'
        elif self.start_time and now < self.start_time:
            return '未开始'
        elif self.end_time and now > self.end_time:
            return '已结束'
        else:
            return '进行中'
    
    def is_available(self):
        if self.status != 'published':
            return False
        now = datetime.now()
        if self.start_time and now < self.start_time:
            return False
        if self.end_time and now > self.end_time:
            return False
        return True

class ExamQuestion(db.Model):
    __tablename__ = 'exam_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    sort_order = db.Column(db.Integer, default=0)
    score = db.Column(db.Integer, default=2)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    __table_args__ = (
        db.UniqueConstraint('exam_id', 'question_id', name='uk_exam_question'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'exam_id': self.exam_id,
            'question_id': self.question_id,
            'sort_order': self.sort_order,
            'score': self.score,
            'question': self.question.to_dict() if self.question else None
        }

class ExamRecord(db.Model):
    __tablename__ = 'exam_records'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    submit_time = db.Column(db.DateTime)
    duration = db.Column(db.Integer, default=0)
    total_score = db.Column(db.Integer, default=0)
    score = db.Column(db.Integer, default=0)
    is_pass = db.Column(db.SmallInteger, default=0)
    is_submitted = db.Column(db.SmallInteger, default=0)
    cheat_count = db.Column(db.Integer, default=0)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    student = db.relationship('User', backref='exam_records', foreign_keys=[student_id])
    answer_details = db.relationship('AnswerDetail', backref='record', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'exam_id': self.exam_id,
            'exam_title': self.exam.title if self.exam else '',
            'student_id': self.student_id,
            'student_name': self.student.real_name if self.student else '',
            'student_no': self.student.student_no if self.student else '',
            'class_name': self.student.class_name if self.student else '',
            'start_time': self.start_time.strftime('%Y-%m-%d %H:%M:%S') if self.start_time else '',
            'submit_time': self.submit_time.strftime('%Y-%m-%d %H:%M:%S') if self.submit_time else '',
            'duration': self.duration,
            'total_score': self.total_score,
            'score': self.score,
            'is_pass': self.is_pass,
            'is_submitted': self.is_submitted,
            'cheat_count': self.cheat_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }

class AnswerDetail(db.Model):
    __tablename__ = 'answer_details'
    
    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('exam_records.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    student_answer = db.Column(db.Text)
    correct_answer = db.Column(db.Text)
    score = db.Column(db.Integer, default=0)
    max_score = db.Column(db.Integer, default=0)
    is_correct = db.Column(db.SmallInteger, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    question = db.relationship('Question', backref='answer_details')
    
    def to_dict(self):
        return {
            'id': self.id,
            'record_id': self.record_id,
            'question_id': self.question_id,
            'student_answer': self.student_answer,
            'correct_answer': self.correct_answer,
            'score': self.score,
            'max_score': self.max_score,
            'is_correct': self.is_correct,
            'question': self.question.to_dict() if self.question else None
        }

class WrongAnswer(db.Model):
    __tablename__ = 'wrong_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'))
    wrong_count = db.Column(db.Integer, default=1)
    last_wrong_time = db.Column(db.DateTime)
    mastered = db.Column(db.SmallInteger, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    student = db.relationship('User', backref='wrong_answers', foreign_keys=[student_id])
    question = db.relationship('Question', backref='wrong_answers')
    exam = db.relationship('Exam', backref='wrong_answers')
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'question_id', name='uk_student_question'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'question_id': self.question_id,
            'exam_id': self.exam_id,
            'wrong_count': self.wrong_count,
            'last_wrong_time': self.last_wrong_time.strftime('%Y-%m-%d %H:%M:%S') if self.last_wrong_time else '',
            'mastered': self.mastered,
            'question': self.question.to_dict() if self.question else None,
            'exam_title': self.exam.title if self.exam else ''
        }

class SystemLog(db.Model):
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    action = db.Column(db.String(100), nullable=False)
    detail = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    user = db.relationship('User', backref='system_logs', foreign_keys=[user_id])
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else '',
            'action': self.action,
            'detail': self.detail,
            'ip_address': self.ip_address,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
