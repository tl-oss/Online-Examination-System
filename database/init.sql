-- ============================================
-- 在线考试系统数据库初始化脚本
-- 数据库: online_exam
-- ============================================
-- 注意：本脚本仅包含表结构创建
-- 推荐使用 run.py 自动初始化（包含测试数据和正确的密码哈希）
-- ============================================

DROP DATABASE IF EXISTS online_exam;
CREATE DATABASE online_exam DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE online_exam;

-- ============================================
-- 用户表
-- ============================================
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码(哈希)',
    real_name VARCHAR(50) NOT NULL COMMENT '真实姓名',
    role ENUM('student', 'teacher', 'admin') NOT NULL DEFAULT 'student' COMMENT '角色',
    student_no VARCHAR(30) UNIQUE COMMENT '学号(仅学生)',
    class_name VARCHAR(50) COMMENT '班级',
    email VARCHAR(100) COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '电话',
    avatar VARCHAR(255) DEFAULT '/static/img/default-avatar.png' COMMENT '头像',
    status TINYINT DEFAULT 1 COMMENT '状态:1正常0禁用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ============================================
-- 题库分类表
-- ============================================
CREATE TABLE question_categories (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL COMMENT '分类名称',
    description VARCHAR(255) COMMENT '描述',
    parent_id INT DEFAULT 0 COMMENT '父级分类',
    sort_order INT DEFAULT 0 COMMENT '排序',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='题库分类表';

-- ============================================
-- 题库表
-- ============================================
CREATE TABLE questions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    category_id INT NOT NULL COMMENT '分类ID',
    type ENUM('single', 'multiple', 'judge', 'fill', 'essay') NOT NULL DEFAULT 'single' 
        COMMENT '题型:single单选,multiple多选,judge判断,fill填空,essay问答',
    difficulty ENUM('easy', 'medium', 'hard') NOT NULL DEFAULT 'medium' COMMENT '难度',
    question_text TEXT NOT NULL COMMENT '题目内容',
    options JSON COMMENT '选项(JSON格式)',
    correct_answer TEXT NOT NULL COMMENT '正确答案',
    analysis TEXT COMMENT '答案解析',
    score INT DEFAULT 2 COMMENT '每题分数',
    teacher_id INT NOT NULL COMMENT '出题教师ID',
    status TINYINT DEFAULT 1 COMMENT '状态:1启用0禁用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES question_categories(id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_category (category_id),
    INDEX idx_type (type),
    INDEX idx_difficulty (difficulty)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='题库表';

-- ============================================
-- 考试表
-- ============================================
CREATE TABLE exams (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL COMMENT '考试标题',
    description TEXT COMMENT '考试说明',
    category_id INT COMMENT '考试分类',
    teacher_id INT NOT NULL COMMENT '创建教师ID',
    total_score INT DEFAULT 100 COMMENT '总分',
    pass_score INT DEFAULT 60 COMMENT '及格分',
    duration INT NOT NULL DEFAULT 60 COMMENT '考试时长(分钟)',
    start_time DATETIME COMMENT '开始时间',
    end_time DATETIME COMMENT '结束时间',
    question_count INT DEFAULT 0 COMMENT '题目数量',
    random_order TINYINT DEFAULT 1 COMMENT '是否随机出题:1是0否',
    show_answer TINYINT DEFAULT 0 COMMENT '考试后是否显示答案:1是0否',
    allow_retake TINYINT DEFAULT 0 COMMENT '是否允许重考:1是0否',
    anti_cheat TINYINT DEFAULT 1 COMMENT '是否启用防作弊:1是0否',
    status ENUM('draft', 'published', 'ended') DEFAULT 'draft' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES question_categories(id) ON DELETE SET NULL,
    INDEX idx_teacher (teacher_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考试表';

-- ============================================
-- 考试题目关联表
-- ============================================
CREATE TABLE exam_questions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    exam_id INT NOT NULL COMMENT '考试ID',
    question_id INT NOT NULL COMMENT '题目ID',
    sort_order INT DEFAULT 0 COMMENT '题目顺序',
    score INT DEFAULT 2 COMMENT '本题分数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
    UNIQUE KEY uk_exam_question (exam_id, question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考试题目关联表';

-- ============================================
-- 考试记录表
-- ============================================
CREATE TABLE exam_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    exam_id INT NOT NULL COMMENT '考试ID',
    student_id INT NOT NULL COMMENT '学生ID',
    start_time DATETIME NOT NULL COMMENT '开始答题时间',
    submit_time DATETIME COMMENT '提交时间',
    duration INT DEFAULT 0 COMMENT '实际用时(秒)',
    total_score INT DEFAULT 0 COMMENT '总分',
    score INT DEFAULT 0 COMMENT '得分',
    is_pass TINYINT DEFAULT 0 COMMENT '是否及格:1是0否',
    is_submitted TINYINT DEFAULT 0 COMMENT '是否已提交:1是0否',
    cheat_count INT DEFAULT 0 COMMENT '作弊次数',
    ip_address VARCHAR(50) COMMENT 'IP地址',
    user_agent VARCHAR(500) COMMENT '浏览器信息',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_exam (exam_id),
    INDEX idx_student (student_id),
    INDEX idx_submitted (is_submitted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考试记录表';

-- ============================================
-- 答题详情表
-- ============================================
CREATE TABLE answer_details (
    id INT PRIMARY KEY AUTO_INCREMENT,
    record_id INT NOT NULL COMMENT '考试记录ID',
    question_id INT NOT NULL COMMENT '题目ID',
    student_answer TEXT COMMENT '学生答案',
    correct_answer TEXT COMMENT '正确答案',
    score INT DEFAULT 0 COMMENT '本题得分',
    max_score INT DEFAULT 0 COMMENT '本题满分',
    is_correct TINYINT DEFAULT 0 COMMENT '是否正确:1是0否',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (record_id) REFERENCES exam_records(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
    INDEX idx_record (record_id),
    INDEX idx_question (question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='答题详情表';

-- ============================================
-- 错题本表
-- ============================================
CREATE TABLE wrong_answers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL COMMENT '学生ID',
    question_id INT NOT NULL COMMENT '题目ID',
    exam_id INT COMMENT '来源考试ID',
    wrong_count INT DEFAULT 1 COMMENT '错误次数',
    last_wrong_time DATETIME COMMENT '最后错误时间',
    mastered TINYINT DEFAULT 0 COMMENT '是否已掌握:1是0否',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE SET NULL,
    UNIQUE KEY uk_student_question (student_id, question_id),
    INDEX idx_student (student_id),
    INDEX idx_mastered (mastered)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='错题本表';

-- ============================================
-- 系统日志表
-- ============================================
CREATE TABLE system_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT COMMENT '操作用户ID',
    action VARCHAR(100) NOT NULL COMMENT '操作类型',
    detail TEXT COMMENT '操作详情',
    ip_address VARCHAR(50) COMMENT 'IP地址',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_id),
    INDEX idx_action (action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统日志表';

-- ============================================
-- 数据库表创建完成
-- ============================================
-- 初始化数据建议通过运行 run.py 自动创建
-- 测试账号密码：
-- 管理员: admin / admin123
-- 教师: teacher1 / 123456, teacher2 / 123456
-- 学生: student1 / 123456 ... student5 / 123456
-- ============================================

SELECT '数据库表创建完成，请运行 run.py 初始化测试数据！' AS message;
