"""
初始化考试数据脚本
创建5场完整的考试，包含各种题型的题目
"""
from app import create_app, db
from app.models import User, QuestionCategory, Question, Exam, ExamQuestion
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import json

app = create_app('development')

def init_exam_data():
    with app.app_context():
        # 1. 确保基础数据存在
        print("=" * 60)
        print("正在初始化考试数据...")
        print("=" * 60)
        
        # 确保管理员存在
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', real_name='系统管理员', role='admin', email='admin@example.com')
            admin.set_password('admin123')
            db.session.add(admin)
            print("✓ 创建管理员账号")
        
        # 确保教师存在
        teacher1 = User.query.filter_by(username='teacher1').first()
        if not teacher1:
            teacher1 = User(username='teacher1', real_name='张老师', role='teacher', email='teacher1@example.com')
            teacher1.set_password('123456')
            db.session.add(teacher1)
            print("✓ 创建教师账号")
        
        teacher2 = User.query.filter_by(username='teacher2').first()
        if not teacher2:
            teacher2 = User(username='teacher2', real_name='李老师', role='teacher', email='teacher2@example.com')
            teacher2.set_password('123456')
            db.session.add(teacher2)
            print("✓ 创建教师账号2")
        
        # 确保学生存在
        students_data = [
            ('student1', '学生张三', '2024001', '计算机1班'),
            ('student2', '学生李四', '2024002', '计算机1班'),
            ('student3', '学生王五', '2024003', '计算机2班'),
            ('student4', '学生赵六', '2024004', '计算机2班'),
            ('student5', '学生钱七', '2024005', '计算机1班'),
        ]
        for username, real_name, student_no, class_name in students_data:
            if not User.query.filter_by(username=username).first():
                student = User(username=username, real_name=real_name, role='student',
                             student_no=student_no, class_name=class_name)
                student.set_password('123456')
                db.session.add(student)
        print("✓ 创建学生账号")
        
        db.session.commit()
        
        # 2. 确保题库分类存在
        categories_data = [
            ('计算机基础', '计算机基础知识', 1),
            ('Python编程', 'Python程序设计', 2),
            ('数据结构', '数据结构与算法', 3),
            ('数据库原理', '数据库原理与应用', 4),
            ('网络技术', '计算机网络技术', 5),
            ('操作系统', '操作系统原理', 6),
            ('软件工程', '软件工程与设计模式', 7),
        ]
        categories = {}
        for name, desc, sort in categories_data:
            cat = QuestionCategory.query.filter_by(name=name).first()
            if not cat:
                cat = QuestionCategory(name=name, description=desc, sort_order=sort)
                db.session.add(cat)
                db.session.flush()
            categories[name] = cat
        print("✓ 题库分类已就绪")
        
        # 刷新获取ID
        db.session.commit()
        for name in categories_data:
            categories[name[0]] = QuestionCategory.query.filter_by(name=name[0]).first()
        
        teacher1 = User.query.filter_by(username='teacher1').first()
        teacher2 = User.query.filter_by(username='teacher2').first()
        
        # 3. 创建题目（如果不存在）
        if Question.query.count() == 0:
            print("正在创建题目...")
            
            questions_data = [
                # === 计算机基础 ===
                {
                    'category': '计算机基础', 'type': 'single', 'difficulty': 'easy',
                    'question': '计算机中用来存储数据的最小单位是？',
                    'options': {"A": "字节(Byte)", "B": "位(bit)", "C": "字(Word)", "D": "双字(Double Word)"},
                    'answer': 'B', 'analysis': '位(bit)是计算机中存储数据的最小单位，表示一个二进制数位。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'single', 'difficulty': 'easy',
                    'question': '1GB等于多少MB？',
                    'options': {"A": "100MB", "B": "512MB", "C": "1024MB", "D": "2048MB"},
                    'answer': 'C', 'analysis': '在计算机中，1GB = 1024MB，采用二进制换算。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'single', 'difficulty': 'medium',
                    'question': '下列哪个不属于输入设备？',
                    'options': {"A": "键盘", "B": "鼠标", "C": "打印机", "D": "扫描仪"},
                    'answer': 'C', 'analysis': '打印机属于输出设备，用于将计算机处理结果输出。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'single', 'difficulty': 'medium',
                    'question': 'CPU的主要功能是？',
                    'options': {"A": "存储数据", "B": "输入数据", "C": "运算和控制", "D": "输出数据"},
                    'answer': 'C', 'analysis': 'CPU是计算机的核心部件，主要负责运算和控制功能。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'single', 'difficulty': 'hard',
                    'question': '下列关于计算机病毒的说法，错误的是？',
                    'options': {"A": "是一种人为编写的程序", "B": "具有自我复制能力", "C": "只感染可执行文件", "D": "可以通过网络传播"},
                    'answer': 'C', 'analysis': '计算机病毒不仅感染可执行文件，还可以感染文档、脚本等多种类型的文件。', 'score': 3
                },
                {
                    'category': '计算机基础', 'type': 'multiple', 'difficulty': 'medium',
                    'question': '下列哪些属于计算机的输出设备？',
                    'options': {"A": "显示器", "B": "键盘", "C": "打印机", "D": "绘图仪"},
                    'answer': 'ACD', 'analysis': '显示器、打印机、绘图仪都是输出设备，键盘是输入设备。', 'score': 4
                },
                {
                    'category': '计算机基础', 'type': 'multiple', 'difficulty': 'easy',
                    'question': '计算机硬件系统由哪几部分组成？',
                    'options': {"A": "运算器", "B": "控制器", "C": "存储器", "D": "输入输出设备"},
                    'answer': 'ABCD', 'analysis': '计算机硬件系统由运算器、控制器、存储器、输入设备和输出设备五大基本部件组成。', 'score': 4
                },
                {
                    'category': '计算机基础', 'type': 'judge', 'difficulty': 'easy',
                    'question': '计算机病毒是一种人为编写的程序。',
                    'options': None, 'answer': '对', 'analysis': '计算机病毒是人为编写的、具有破坏性的程序代码。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'judge', 'difficulty': 'easy',
                    'question': '1KB等于1000字节。',
                    'options': None, 'answer': '错', 'analysis': '1KB等于1024字节，采用二进制换算。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'fill', 'difficulty': 'easy',
                    'question': '计算机网络中，HTTP协议的默认端口号是____。',
                    'options': None, 'answer': '80', 'analysis': 'HTTP协议默认使用80端口。', 'score': 2
                },
                {
                    'category': '计算机基础', 'type': 'fill', 'difficulty': 'medium',
                    'question': '计算机中，1个字节等于____位二进制数。',
                    'options': None, 'answer': '8', 'analysis': '1字节(Byte) = 8位(bit)。', 'score': 2
                },
                
                # === Python编程 ===
                {
                    'category': 'Python编程', 'type': 'single', 'difficulty': 'easy',
                    'question': 'Python中用于定义函数的关键字是？',
                    'options': {"A": "function", "B": "def", "C": "func", "D": "define"},
                    'answer': 'B', 'analysis': 'Python使用def关键字来定义函数。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'single', 'difficulty': 'easy',
                    'question': 'Python中列表使用什么符号表示？',
                    'options': {"A": "{}", "B": "[]", "C": "()", "D": "<>"},
                    'answer': 'B', 'analysis': 'Python中列表使用方括号[]表示。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'single', 'difficulty': 'medium',
                    'question': '以下哪个不是Python的数据类型？',
                    'options': {"A": "int", "B": "string", "C": "float", "D": "char"},
                    'answer': 'D', 'analysis': 'Python中没有char类型，字符用长度为1的字符串表示。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'single', 'difficulty': 'medium',
                    'question': 'Python中获取列表长度的函数是？',
                    'options': {"A": "count()", "B": "size()", "C": "len()", "D": "length()"},
                    'answer': 'C', 'analysis': 'len()函数用于获取列表、字符串等序列的长度。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'single', 'difficulty': 'hard',
                    'question': '以下关于Python装饰器的说法，正确的是？',
                    'options': {"A": "装饰器只能装饰函数", "B": "装饰器会修改原函数的代码", "C": "装饰器可以在不修改原函数代码的情况下扩展功能", "D": "装饰器不能嵌套使用"},
                    'answer': 'C', 'analysis': '装饰器的核心作用是在不修改原函数代码的情况下，动态扩展函数的功能。', 'score': 3
                },
                {
                    'category': 'Python编程', 'type': 'multiple', 'difficulty': 'medium',
                    'question': 'Python中哪些是不可变数据类型？',
                    'options': {"A": "列表(list)", "B": "元组(tuple)", "C": "字符串(str)", "D": "字典(dict)"},
                    'answer': 'BC', 'analysis': 'Python中元组(tuple)和字符串(str)是不可变数据类型。', 'score': 4
                },
                {
                    'category': 'Python编程', 'type': 'multiple', 'difficulty': 'easy',
                    'question': '以下哪些是Python的内置函数？',
                    'options': {"A": "print()", "B": "len()", "C": "type()", "D": "echo()"},
                    'answer': 'ABC', 'analysis': 'print()、len()、type()都是Python内置函数，echo()不是Python函数。', 'score': 4
                },
                {
                    'category': 'Python编程', 'type': 'judge', 'difficulty': 'medium',
                    'question': 'Python中变量使用前需要先声明类型。',
                    'options': None, 'answer': '错', 'analysis': 'Python是动态类型语言，变量使用前不需要声明类型。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'judge', 'difficulty': 'easy',
                    'question': 'Python是一种解释型编程语言。',
                    'options': None, 'answer': '对', 'analysis': 'Python是解释型语言，代码在运行时逐行解释执行。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'fill', 'difficulty': 'easy',
                    'question': 'Python中获取列表长度的函数是____。',
                    'options': None, 'answer': 'len()', 'analysis': 'len()函数用于获取列表、字符串等序列的长度。', 'score': 2
                },
                {
                    'category': 'Python编程', 'type': 'fill', 'difficulty': 'medium',
                    'question': 'Python中用于定义类的关键字是____。',
                    'options': None, 'answer': 'class', 'analysis': 'Python使用class关键字定义类。', 'score': 2
                },
                
                # === 数据结构 ===
                {
                    'category': '数据结构', 'type': 'single', 'difficulty': 'medium',
                    'question': '栈的特点是？',
                    'options': {"A": "先进先出", "B": "后进先出", "C": "随机存取", "D": "顺序存取"},
                    'answer': 'B', 'analysis': '栈是一种后进先出(LIFO)的数据结构。', 'score': 2
                },
                {
                    'category': '数据结构', 'type': 'single', 'difficulty': 'hard',
                    'question': '快速排序的平均时间复杂度是？',
                    'options': {"A": "O(n)", "B": "O(n^2)", "C": "O(nlogn)", "D": "O(logn)"},
                    'answer': 'C', 'analysis': '快速排序的平均时间复杂度为O(nlogn)。', 'score': 3
                },
                {
                    'category': '数据结构', 'type': 'single', 'difficulty': 'medium',
                    'question': '队列的特点是？',
                    'options': {"A": "先进先出", "B": "后进先出", "C": "随机存取", "D": "双端存取"},
                    'answer': 'A', 'analysis': '队列是一种先进先出(FIFO)的数据结构。', 'score': 2
                },
                {
                    'category': '数据结构', 'type': 'single', 'difficulty': 'hard',
                    'question': '以下哪种数据结构适合实现递归调用？',
                    'options': {"A": "队列", "B": "栈", "C": "链表", "D": "树"},
                    'answer': 'B', 'analysis': '栈的后进先出特性天然适合实现递归调用的保存和恢复。', 'score': 3
                },
                {
                    'category': '数据结构', 'type': 'multiple', 'difficulty': 'medium',
                    'question': '以下哪些是线性数据结构？',
                    'options': {"A": "数组", "B": "链表", "C": "栈", "D": "二叉树"},
                    'answer': 'ABC', 'analysis': '数组、链表、栈都是线性结构，二叉树是非线性结构。', 'score': 4
                },
                {
                    'category': '数据结构', 'type': 'judge', 'difficulty': 'easy',
                    'question': '栈是一种先进先出(FIFO)的数据结构。',
                    'options': None, 'answer': '错', 'analysis': '栈是后进先出(LIFO)，队列才是先进先出(FIFO)。', 'score': 2
                },
                {
                    'category': '数据结构', 'type': 'fill', 'difficulty': 'medium',
                    'question': '二叉树的遍历方式有前序、中序、后序和____遍历。',
                    'options': None, 'answer': '层序', 'analysis': '二叉树的四种遍历方式：前序、中序、后序和层序遍历。', 'score': 2
                },
                
                # === 数据库原理 ===
                {
                    'category': '数据库原理', 'type': 'single', 'difficulty': 'medium',
                    'question': 'SQL中用于查询数据的关键字是？',
                    'options': {"A": "INSERT", "B": "UPDATE", "C": "SELECT", "D": "DELETE"},
                    'answer': 'C', 'analysis': 'SELECT是SQL中用于查询数据的关键字。', 'score': 2
                },
                {
                    'category': '数据库原理', 'type': 'single', 'difficulty': 'medium',
                    'question': '数据库中，主键的特点是？',
                    'options': {"A": "可以为空", "B": "可以重复", "C": "唯一且不为空", "D": "只能是数字"},
                    'answer': 'C', 'analysis': '主键必须唯一且不能为空，用于唯一标识表中的每一行数据。', 'score': 2
                },
                {
                    'category': '数据库原理', 'type': 'single', 'difficulty': 'hard',
                    'question': '在数据库设计中，消除多值依赖属于第几范式？',
                    'options': {"A": "第一范式", "B": "第二范式", "C": "第三范式", "D": "第四范式"},
                    'answer': 'D', 'analysis': '第四范式要求消除多值依赖。', 'score': 3
                },
                {
                    'category': '数据库原理', 'type': 'multiple', 'difficulty': 'medium',
                    'question': '下列哪些是SQL中的数据定义语言(DDL)？',
                    'options': {"A": "CREATE", "B": "ALTER", "C": "INSERT", "D": "DROP"},
                    'answer': 'ABD', 'analysis': 'CREATE、ALTER、DROP属于DDL，INSERT属于DML。', 'score': 4
                },
                {
                    'category': '数据库原理', 'type': 'judge', 'difficulty': 'easy',
                    'question': 'SQL语句是不区分大小写的。',
                    'options': None, 'answer': '对', 'analysis': 'SQL的关键字是不区分大小写的，但表名和字段名在某些数据库中区分。', 'score': 2
                },
                {
                    'category': '数据库原理', 'type': 'fill', 'difficulty': 'medium',
                    'question': 'SQL中用于去除重复记录的关键字是____。',
                    'options': None, 'answer': 'DISTINCT', 'analysis': '使用DISTINCT关键字可以去除查询结果中的重复记录。', 'score': 2
                },
                
                # === 网络技术 ===
                {
                    'category': '网络技术', 'type': 'single', 'difficulty': 'medium',
                    'question': 'TCP/IP协议中，TCP工作在哪一层？',
                    'options': {"A": "网络层", "B": "传输层", "C": "应用层", "D": "数据链路层"},
                    'answer': 'B', 'analysis': 'TCP工作在传输层，提供可靠的端到端通信。', 'score': 2
                },
                {
                    'category': '网络技术', 'type': 'single', 'difficulty': 'easy',
                    'question': 'IP地址192.168.1.1属于哪一类地址？',
                    'options': {"A": "A类", "B": "B类", "C": "C类", "D": "D类"},
                    'answer': 'C', 'analysis': '192.168.x.x属于C类私有IP地址。', 'score': 2
                },
                {
                    'category': '网络技术', 'type': 'multiple', 'difficulty': 'medium',
                    'question': '以下哪些是应用层协议？',
                    'options': {"A": "HTTP", "B": "FTP", "C": "TCP", "D": "SMTP"},
                    'answer': 'ABD', 'analysis': 'HTTP、FTP、SMTP都是应用层协议，TCP是传输层协议。', 'score': 4
                },
                {
                    'category': '网络技术', 'type': 'judge', 'difficulty': 'easy',
                    'question': 'DNS的作用是将域名解析为IP地址。',
                    'options': None, 'answer': '对', 'analysis': 'DNS(Domain Name System)用于将域名解析为对应的IP地址。', 'score': 2
                },
                {
                    'category': '网络技术', 'type': 'fill', 'difficulty': 'medium',
                    'question': 'HTTPS协议使用的默认端口号是____。',
                    'options': None, 'answer': '443', 'analysis': 'HTTPS协议默认使用443端口。', 'score': 2
                },
                
                # === 操作系统 ===
                {
                    'category': '操作系统', 'type': 'single', 'difficulty': 'medium',
                    'question': '进程和线程的主要区别是？',
                    'options': {"A": "进程比线程快", "B": "线程是资源分配的基本单位", "C": "进程是资源分配的基本单位，线程是CPU调度的基本单位", "D": "线程有独立的地址空间"},
                    'answer': 'C', 'analysis': '进程是资源分配的基本单位，线程是CPU调度的基本单位，同一进程的线程共享地址空间。', 'score': 2
                },
                {
                    'category': '操作系统', 'type': 'single', 'difficulty': 'hard',
                    'question': '以下哪种进程调度算法可能导致"饥饿"现象？',
                    'options': {"A": "先来先服务(FCFS)", "B": "短作业优先(SJF)", "C": "时间片轮转(RR)", "D": "多级反馈队列"},
                    'answer': 'B', 'analysis': '短作业优先算法可能导致长作业长时间得不到执行，产生饥饿现象。', 'score': 3
                },
                {
                    'category': '操作系统', 'type': 'multiple', 'difficulty': 'medium',
                    'question': '以下哪些是进程的状态？',
                    'options': {"A": "就绪态", "B": "运行态", "C": "阻塞态", "D": "挂起态"},
                    'answer': 'ABCD', 'analysis': '进程通常有就绪、运行、阻塞三种基本状态，挂起也是一种常见状态。', 'score': 4
                },
                {
                    'category': '操作系统', 'type': 'judge', 'difficulty': 'easy',
                    'question': '死锁的产生需要同时满足四个必要条件。',
                    'options': None, 'answer': '对', 'analysis': '死锁的四个必要条件：互斥、占有并请求、不可剥夺、循环等待。', 'score': 2
                },
                {
                    'category': '操作系统', 'type': 'fill', 'difficulty': 'medium',
                    'question': '操作系统中，____是CPU分配的基本单位。',
                    'options': None, 'answer': '线程', 'analysis': '线程是CPU调度和分配的基本单位，进程是资源分配的基本单位。', 'score': 2
                },
                
                # === 软件工程 ===
                {
                    'category': '软件工程', 'type': 'single', 'difficulty': 'medium',
                    'question': '软件生命周期中，哪个阶段的工作量最大？',
                    'options': {"A": "需求分析", "B": "设计", "C": "编码", "D": "维护"},
                    'answer': 'D', 'analysis': '软件维护阶段的工作量通常占整个软件生命周期的60%-80%。', 'score': 2
                },
                {
                    'category': '软件工程', 'type': 'single', 'difficulty': 'hard',
                    'question': '以下哪个不是面向对象的基本特性？',
                    'options': {"A": "封装", "B": "继承", "C": "多态", "D": "编译"},
                    'answer': 'D', 'analysis': '面向对象的三大基本特性是：封装、继承、多态。编译不是面向对象特性。', 'score': 3
                },
                {
                    'category': '软件工程', 'type': 'multiple', 'difficulty': 'medium',
                    'question': '以下哪些是软件设计模式？',
                    'options': {"A": "单例模式", "B": "工厂模式", "C": "观察者模式", "D": "递归模式"},
                    'answer': 'ABC', 'analysis': '单例、工厂、观察者都是常见的设计模式，递归不是设计模式。', 'score': 4
                },
                {
                    'category': '软件工程', 'type': 'judge', 'difficulty': 'easy',
                    'question': '敏捷开发强调快速迭代和用户反馈。',
                    'options': None, 'answer': '对', 'analysis': '敏捷开发的核心是快速迭代、持续交付和用户反馈。', 'score': 2
                },
                {
                    'category': '软件工程', 'type': 'fill', 'difficulty': 'medium',
                    'question': '软件测试中，____测试是指不考虑内部结构，只检查功能是否正常。',
                    'options': None, 'answer': '黑盒', 'analysis': '黑盒测试只关注输入输出，不考虑代码内部结构；白盒测试关注代码逻辑。', 'score': 2
                },
            ]
            
            for q_data in questions_data:
                cat = categories[q_data['category']]
                options_json = json.dumps(q_data['options'], ensure_ascii=False) if q_data['options'] else None
                question = Question(
                    category_id=cat.id,
                    type=q_data['type'],
                    difficulty=q_data['difficulty'],
                    question_text=q_data['question'],
                    options=options_json,
                    correct_answer=q_data['answer'],
                    analysis=q_data['analysis'],
                    score=q_data['score'],
                    teacher_id=teacher1.id
                )
                db.session.add(question)
            
            db.session.commit()
            print(f"✓ 创建了 {len(questions_data)} 道题目")
        
        # 获取所有题目
        all_questions = Question.query.all()
        print(f"当前题库共有 {len(all_questions)} 道题目")
        
        # 4. 创建5场考试
        if Exam.query.count() == 0:
            print("正在创建5场考试...")
            
            # 辅助函数：从题库中选题
            def get_questions_by_category(cat_name, count=None, types=None):
                qs = Question.query.filter(Question.category.has(name=cat_name))
                if types:
                    qs = qs.filter(Question.type.in_(types))
                qs = qs.all()
                if count and len(qs) > count:
                    import random
                    return random.sample(qs, count)
                return qs
            
            # 考试1：计算机基础知识测验
            exam1 = Exam(
                title='计算机基础知识测验',
                description='考察学生对计算机基础知识的掌握情况，包括计算机组成、存储单位、输入输出设备等内容。',
                category_id=categories['计算机基础'].id,
                teacher_id=teacher1.id,
                total_score=100,
                pass_score=60,
                duration=60,
                start_time=datetime.now(),
                end_time=datetime.now() + timedelta(days=365),
                random_order=1,
                show_answer=1,
                allow_retake=1,
                anti_cheat=1,
                status='published'
            )
            db.session.add(exam1)
            db.session.flush()
            
            # 为考试1添加题目（10道）
            qs1 = get_questions_by_category('计算机基础', 10)
            for i, q in enumerate(qs1):
                eq = ExamQuestion(exam_id=exam1.id, question_id=q.id, sort_order=i+1, score=10)
                db.session.add(eq)
            exam1.question_count = len(qs1)
            print(f"✓ 创建考试1：计算机基础知识测验（{len(qs1)}道题）")
            
            # 考试2：Python编程基础测试
            exam2 = Exam(
                title='Python编程基础测试',
                description='Python语言基础知识测试，包括基本语法、数据类型、函数定义等内容。',
                category_id=categories['Python编程'].id,
                teacher_id=teacher1.id,
                total_score=100,
                pass_score=60,
                duration=90,
                start_time=datetime.now(),
                end_time=datetime.now() + timedelta(days=365),
                random_order=1,
                show_answer=1,
                allow_retake=1,
                anti_cheat=1,
                status='published'
            )
            db.session.add(exam2)
            db.session.flush()
            
            qs2 = get_questions_by_category('Python编程', 10)
            for i, q in enumerate(qs2):
                eq = ExamQuestion(exam_id=exam2.id, question_id=q.id, sort_order=i+1, score=10)
                db.session.add(eq)
            exam2.question_count = len(qs2)
            print(f"✓ 创建考试2：Python编程基础测试（{len(qs2)}道题）")
            
            # 考试3：数据结构期中考试
            exam3 = Exam(
                title='数据结构期中考试',
                description='数据结构课程期中考试，考察栈、队列、排序算法等内容。',
                category_id=categories['数据结构'].id,
                teacher_id=teacher2.id,
                total_score=100,
                pass_score=60,
                duration=120,
                start_time=datetime.now(),
                end_time=datetime.now() + timedelta(days=30),
                random_order=1,
                show_answer=0,
                allow_retake=0,
                anti_cheat=1,
                status='published'
            )
            db.session.add(exam3)
            db.session.flush()
            
            qs3 = get_questions_by_category('数据结构', 10)
            for i, q in enumerate(qs3):
                eq = ExamQuestion(exam_id=exam3.id, question_id=q.id, sort_order=i+1, score=10)
                db.session.add(eq)
            exam3.question_count = len(qs3)
            print(f"✓ 创建考试3：数据结构期中考试（{len(qs3)}道题）")
            
            # 考试4：综合能力测验（混合多个分类）
            exam4 = Exam(
                title='计算机综合能力测验',
                description='综合考察计算机基础、数据库原理、网络技术等多个领域的知识。',
                category_id=categories['计算机基础'].id,
                teacher_id=teacher1.id,
                total_score=100,
                pass_score=60,
                duration=90,
                start_time=datetime.now(),
                end_time=datetime.now() + timedelta(days=365),
                random_order=1,
                show_answer=1,
                allow_retake=1,
                anti_cheat=1,
                status='published'
            )
            db.session.add(exam4)
            db.session.flush()
            
            # 混合题目：各分类选几道
            import random
            qs4_mix = []
            for cat_name in ['计算机基础', '数据库原理', '网络技术', '操作系统']:
                cat_qs = get_questions_by_category(cat_name, 3)
                qs4_mix.extend(cat_qs)
            qs4_mix = qs4_mix[:12]  # 取12道
            
            for i, q in enumerate(qs4_mix):
                eq = ExamQuestion(exam_id=exam4.id, question_id=q.id, sort_order=i+1, score=8 if i < 10 else 10)
                db.session.add(eq)
            exam4.question_count = len(qs4_mix)
            print(f"✓ 创建考试4：计算机综合能力测验（{len(qs4_mix)}道题）")
            
            # 考试5：编程与算法挑战
            exam5 = Exam(
                title='编程与算法挑战',
                description='高级编程与算法题目，考察Python高级特性、数据结构应用和软件工程知识。',
                category_id=categories['Python编程'].id,
                teacher_id=teacher2.id,
                total_score=100,
                pass_score=70,
                duration=120,
                start_time=datetime.now() + timedelta(days=1),
                end_time=datetime.now() + timedelta(days=365),
                random_order=0,
                show_answer=1,
                allow_retake=1,
                anti_cheat=1,
                status='published'
            )
            db.session.add(exam5)
            db.session.flush()
            
            qs5 = []
            qs5.extend(get_questions_by_category('Python编程', 3))
            qs5.extend(get_questions_by_category('数据结构', 4))
            qs5.extend(get_questions_by_category('软件工程', 3))
            qs5 = qs5[:10]
            
            for i, q in enumerate(qs5):
                eq = ExamQuestion(exam_id=exam5.id, question_id=q.id, sort_order=i+1, score=10)
                db.session.add(eq)
            exam5.question_count = len(qs5)
            print(f"✓ 创建考试5：编程与算法挑战（{len(qs5)}道题）")
            
            db.session.commit()
        
        # 统计
        exam_count = Exam.query.count()
        question_count = Question.query.count()
        exam_question_count = ExamQuestion.query.count()
        
        print("\n" + "=" * 60)
        print("数据初始化完成！")
        print("=" * 60)
        print(f"用户总数: {User.query.count()}")
        print(f"题库分类: {QuestionCategory.query.count()}")
        print(f"题目总数: {question_count}")
        print(f"考试总数: {exam_count}")
        print(f"考试题目关联: {exam_question_count}")
        print("=" * 60)
        
        # 显示考试列表
        print("\n已创建的考试：")
        for exam in Exam.query.all():
            eq_count = ExamQuestion.query.filter_by(exam_id=exam.id).count()
            print(f"  [{exam.id}] {exam.title} ({eq_count}道题, {exam.duration}分钟, 状态:{exam.status})")

if __name__ == '__main__':
    init_exam_data()
