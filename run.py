import os
from app import create_app, db
from app.models import User, QuestionCategory, Question, Exam

app = create_app('development')

def init_database():
    with app.app_context():
        db.create_all()
        print('数据库表创建成功')
        
        if User.query.count() == 0:
            from werkzeug.security import generate_password_hash
            
            admin = User(
                username='admin',
                real_name='系统管理员',
                role='admin',
                email='admin@example.com'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            teacher1 = User(
                username='teacher1',
                real_name='张老师',
                role='teacher',
                email='teacher1@example.com'
            )
            teacher1.set_password('123456')
            db.session.add(teacher1)
            
            teacher2 = User(
                username='teacher2',
                real_name='李老师',
                role='teacher',
                email='teacher2@example.com'
            )
            teacher2.set_password('123456')
            db.session.add(teacher2)
            
            students = [
                ('student1', '学生张三', '2024001', '计算机1班'),
                ('student2', '学生李四', '2024002', '计算机1班'),
                ('student3', '学生王五', '2024003', '计算机2班'),
                ('student4', '学生赵六', '2024004', '计算机2班'),
                ('student5', '学生钱七', '2024005', '计算机1班'),
            ]
            
            for username, real_name, student_no, class_name in students:
                student = User(
                    username=username,
                    real_name=real_name,
                    role='student',
                    student_no=student_no,
                    class_name=class_name
                )
                student.set_password('123456')
                db.session.add(student)
            
            db.session.commit()
            print('初始用户数据插入成功')
        
        if QuestionCategory.query.count() == 0:
            categories = [
                ('计算机基础', '计算机基础知识', 1),
                ('Python编程', 'Python程序设计', 2),
                ('数据结构', '数据结构与算法', 3),
                ('数据库原理', '数据库原理与应用', 4),
                ('网络技术', '计算机网络技术', 5),
            ]
            for name, desc, sort in categories:
                cat = QuestionCategory(name=name, description=desc, sort_order=sort)
                db.session.add(cat)
            db.session.commit()
            print('题库分类数据插入成功')
        
        print('数据库初始化完成')

if __name__ == '__main__':
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
    
    init_database()
    app.run(host='0.0.0.0', port=5000, debug=True)
