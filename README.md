# Flask 在线考试系统

一个功能完整的在线考试系统，基于 Flask + MySQL + Bootstrap5 + ECharts 开发。

## 功能特性

### 核心功能
- ✅ **学生登录** - 支持学生/教师/管理员三种角色登录
- ✅ **教师后台** - 完整的题库、考试、成绩管理功能
- ✅ **在线答题** - 支持单选、多选、判断、填空、问答五种题型
- ✅ **自动判分** - 客观题自动判分，主观题支持人工判分
- ✅ **题库管理** - 题目增删改查、分类管理、Excel批量导入导出
- ✅ **成绩统计** - 多维度成绩分析、ECharts可视化图表
- ✅ **错题本** - 自动收集错题、在线练习、标记掌握
- ✅ **Excel导出** - 支持题库、成绩导出为Excel文件
- ✅ **考试倒计时** - 实时倒计时、时间到自动提交
- ✅ **防作弊功能** - 切屏检测、复制检测、5次警告强制交卷

### 技术亮点
- **Flask Blueprint 模块化架构** - 路由分层，代码结构清晰
- **Flask-Login 会话管理** - 安全的用户认证机制
- **Flask-SQLAlchemy ORM** - 数据库操作安全便捷
- **Werkzeug 密码加密** - 密码哈希存储，安全可靠
- **Jinja2 模板引擎** - 自定义过滤器，模板复用
- **Bootstrap5 响应式设计** - 美观的界面，支持移动端
- **ECharts 数据可视化** - 柱状图、折线图、饼图多维度展示
- **Pandas + OpenPyXL** - 强大的Excel导入导出功能
- **AJAX 异步交互** - 流畅的用户体验
- **装饰器权限控制** - 教师/学生/管理员权限分离

## 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Python | 3.8+ | 编程语言 |
| Flask | 3.0.0 | Web框架 |
| Flask-SQLAlchemy | 3.1.1 | ORM框架 |
| Flask-Login | 0.6.3 | 用户认证 |
| Flask-WTF | 1.2.1 | 表单验证 |
| PyMySQL | 1.1.0 | MySQL驱动 |
| Pandas | 2.1.4 | 数据处理 |
| OpenPyXL | 3.1.2 | Excel处理 |
| MySQL | 5.7+ | 数据库 |
| Bootstrap | 5.3.2 | 前端框架 |
| ECharts | 5.4.3 | 图表库 |
| jQuery | 3.7.1 | JS库 |

## 项目结构

```
在线考试系统/
├── app/                          # 应用主目录
│   ├── __init__.py              # Flask应用工厂
│   ├── models.py                # 数据库模型
│   ├── routes/                  # 路由模块
│   │   ├── __init__.py
│   │   ├── auth.py             # 认证相关路由
│   │   ├── main.py             # 首页路由
│   │   ├── teacher.py          # 教师后台路由
│   │   └── student.py          # 学生端路由
│   ├── templates/               # 模板目录
│   │   ├── base.html           # 基础模板
│   │   ├── login.html          # 登录页
│   │   ├── register.html       # 注册页
│   │   ├── profile.html        # 个人中心
│   │   ├── edit_profile.html   # 修改信息
│   │   ├── change_password.html # 修改密码
│   │   ├── teacher/            # 教师端模板
│   │   │   ├── _nav.html
│   │   │   ├── dashboard.html
│   │   │   ├── questions.html
│   │   │   ├── question_form.html
│   │   │   ├── exams.html
│   │   │   ├── exam_form.html
│   │   │   ├── exam_questions.html
│   │   │   ├── records.html
│   │   │   ├── record_detail.html
│   │   │   └── statistics.html
│   │   └── student/            # 学生端模板
│   │       ├── _nav.html
│   │       ├── dashboard.html
│   │       ├── exams.html
│   │       ├── exam_info.html
│   │       ├── take_exam.html
│   │       ├── records.html
│   │       ├── record_detail.html
│   │       ├── wrong_answers.html
│   │       ├── practice_wrong.html
│   │       └── statistics.html
│   ├── static/                  # 静态资源
│   │   ├── css/
│   │   │   └── style.css       # 全局样式
│   │   └── js/
│   │       └── common.js       # 通用JS函数
│   └── utils/                   # 工具函数
│       ├── __init__.py
│       ├── helpers.py          # 辅助函数、权限装饰器
│       ├── excel.py            # Excel导入导出
│       └── filters.py          # Jinja2模板过滤器
├── config.py                    # 配置文件
├── requirements.txt             # 依赖包列表
├── run.py                       # 项目入口文件
├── database.sql                 # 数据库初始化脚本
└── README.md                    # 项目说明文档
```

## 数据库设计

系统包含9张核心数据表：

### 1. users (用户表)
- 存储管理员、教师、学生信息
- 密码使用Werkzeug哈希加密存储
- 支持学生学号、班级等信息

### 2. question_categories (题库分类表)
- 支持多级分类
- 包含分类名称、描述、排序

### 3. questions (题库表)
- 支持5种题型：单选、多选、判断、填空、问答
- 支持难度等级：简单、中等、困难
- 选项使用JSON格式存储
- 包含答案解析字段

### 4. exams (考试表)
- 考试基本信息：标题、说明、时长、总分、及格分
- 时间控制：开始时间、结束时间
- 功能配置：随机出题、显示答案、允许重考、防作弊
- 状态管理：草稿、已发布、已结束

### 5. exam_questions (考试题目关联表)
- 考试与题目的多对多关联
- 支持每题单独设置分值
- 支持题目排序

### 6. exam_records (考试记录表)
- 记录学生每次考试的结果
- 包含开始时间、提交时间、用时、得分
- 记录作弊次数、IP地址、浏览器信息

### 7. answer_details (答题详情表)
- 记录每道题的答题详情
- 包含学生答案、正确答案、得分情况
- 用于成绩详情展示和错题收集

### 8. wrong_answers (错题本表)
- 自动收集学生错题
- 记录错误次数、最后错误时间
- 支持标记已掌握

### 9. system_logs (系统日志表)
- 记录用户操作日志
- 包含操作类型、详情、IP地址

## 部署教程

### 一、环境准备

#### 1. 安装 Python 3.8+
```bash
# Windows 下载安装包安装
# 下载地址: https://www.python.org/downloads/

# 验证安装
python --version
pip --version
```

#### 2. 安装 MySQL 5.7+
```bash
# Windows 下载 MySQL Installer 安装
# 下载地址: https://dev.mysql.com/downloads/installer/

# 安装时设置 root 密码为: 111111

# 验证安装
mysql --version
```

#### 3. 创建数据库
```sql
-- 登录 MySQL
mysql -u root -p111111

-- 创建数据库
CREATE DATABASE online_exam DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 退出
exit;
```

### 二、项目部署

#### 1. 下载项目代码
将项目文件解压到指定目录，例如：`E:\在线考试系统`

#### 2. 安装依赖包
```bash
# 进入项目目录
cd E:\在线考试系统

# 创建虚拟环境（可选但推荐）
python -m venv venv
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

#### 3. 配置数据库连接
打开 `config.py` 文件，确认数据库配置：
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:111111@localhost:3306/online_exam?charset=utf8mb4'
```

如果你的MySQL配置不同，请修改对应的账号密码。

#### 4. 初始化数据库
系统提供两种初始化方式：

**方式一：自动初始化（推荐）**
```bash
# 直接运行项目，系统会自动创建表和初始数据
python run.py
```

**方式二：手动导入SQL**
```bash
# 导入数据库脚本
mysql -u root -p111111 online_exam < database.sql
```

#### 5. 启动项目
```bash
python run.py
```

启动成功后会看到：
```
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

### 三、访问系统

在浏览器中访问：`http://localhost:5000`

### 四、测试账号

系统初始化后会创建以下测试账号：

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 系统管理员 |
| 教师 | teacher1 | 123456 | 张老师 |
| 教师 | teacher2 | 123456 | 李老师 |
| 学生 | student1 | 123456 | 学生张三（2024001，计算机1班） |
| 学生 | student2 | 123456 | 学生李四（2024002，计算机1班） |
| 学生 | student3 | 123456 | 学生王五（2024003，计算机2班） |
| 学生 | student4 | 123456 | 学生赵六（2024004，计算机2班） |
| 学生 | student5 | 123456 | 学生钱七（2024005，计算机1班） |

### 五、生产环境部署（Windows Server）

#### 1. 安装 IIS
- 打开「服务器管理器」→「添加角色和功能」
- 选择「Web 服务器(IIS)」，包含 CGI 功能

#### 2. 安装 wfastcgi
```bash
pip install wfastcgi
wfastcgi-enable
```

#### 3. 配置 IIS 网站
1. 打开 IIS 管理器，添加网站
2. 物理路径选择项目目录：`E:\在线考试系统`
3. 绑定端口，例如 80 或 5000

#### 4. 配置 web.config
在项目根目录创建 `web.config` 文件：
```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <system.webServer>
        <handlers>
            <add name="Python FastCGI" 
                 path="*" 
                 verb="*" 
                 modules="FastCgiModule" 
                 scriptProcessor="C:\Python39\python.exe|C:\Python39\Lib\site-packages\wfastcgi.py" 
                 resourceType="Unspecified" 
                 requireAccess="Script"/>
        </handlers>
        <security>
            <requestFiltering>
                <requestLimits maxAllowedContentLength="16777216"/>
            </requestFiltering>
        </security>
    </system.webServer>
    <appSettings>
        <add key="WSGI_HANDLER" value="run.app"/>
        <add key="PYTHONPATH" value="E:\在线考试系统"/>
    </appSettings>
</configuration>
```

#### 5. 设置目录权限
- 给项目目录添加 `IIS_IUSRS` 用户的读写权限
- 给 `uploads` 目录添加完全控制权限

### 六、生产环境部署（Linux）

#### 1. 安装 Nginx
```bash
yum install nginx -y  # CentOS
apt install nginx -y  # Ubuntu
```

#### 2. 安装 uWSGI
```bash
pip install uwsgi
```

#### 3. 创建 uWSGI 配置文件
创建 `uwsgi.ini`：
```ini
[uwsgi]
socket = 127.0.0.1:5000
wsgi-file = run.py
callable = app
processes = 4
threads = 2
master = true
vacuum = true
```

#### 4. 配置 Nginx
创建 `/etc/nginx/conf.d/exam.conf`：
```nginx
server {
    listen 80;
    server_name exam.example.com;
    
    location / {
        include uwsgi_params;
        uwsgi_pass 127.0.0.1:5000;
    }
    
    location /static {
        alias /path/to/project/app/static;
        expires 30d;
    }
}
```

#### 5. 启动服务
```bash
# 启动 uWSGI
uwsgi -d --ini uwsgi.ini

# 重启 Nginx
nginx -s reload
```

## 功能使用指南

### 教师端使用流程
1. **登录系统** - 使用教师账号登录
2. **题库管理** - 创建题目分类，添加/导入题目
3. **创建考试** - 填写考试信息，选择题目，设置分值
4. **发布考试** - 将考试状态改为「已发布」
5. **监控考试** - 查看学生答题记录和成绩
6. **统计分析** - 查看班级成绩统计和图表分析

### 学生端使用流程
1. **注册账号** - 学生自行注册账号
2. **查看考试** - 在考试列表中查看可参加的考试
3. **参加考试** - 点击「参加考试」，阅读考试须知后开始答题
4. **在线答题** - 逐题作答，支持随时保存答案
5. **提交试卷** - 答题完成后手动提交，或时间到自动提交
6. **查看成绩** - 提交后可立即查看成绩和答题详情
7. **错题练习** - 在错题本中练习做错的题目
8. **学习统计** - 查看个人学习数据统计

### Excel 导入模板说明

导入题库的Excel文件需包含以下列：

| 列名 | 必填 | 说明 |
|------|------|------|
| 题型 | 是 | 单选/多选/判断/填空/问答 |
| 分类 | 是 | 题库分类名称 |
| 难度 | 是 | 简单/中等/困难 |
| 题目内容 | 是 | 题目的具体内容 |
| 选项A | 单选/多选 | 选项A内容 |
| 选项B | 单选/多选 | 选项B内容 |
| 选项C | 单选/多选 | 选项C内容 |
| 选项D | 单选/多选 | 选项D内容 |
| 选项E | 可选 | 选项E内容 |
| 选项F | 可选 | 选项F内容 |
| 正确答案 | 是 | 单选:A/B/C/D，多选:ACD，判断:对/错 |
| 答案解析 | 可选 | 题目解析说明 |
| 分值 | 是 | 每题分数，默认2分 |

## 防作弊功能说明

系统启用防作弊功能后，会检测以下行为：

1. **切屏检测** - 学生切换浏览器标签页或最小化窗口
2. **复制检测** - 学生尝试复制页面内容
3. **剪切检测** - 学生尝试剪切页面内容
4. **右键菜单** - 学生右键点击页面
5. **快捷键检测** - Ctrl+C/Ctrl+V/Ctrl+X等快捷键
6. **开发者工具** - 学生尝试打开F12开发者工具
7. **全屏检测** - 学生退出全屏模式

**处理规则：**
- 每次检测到可疑行为，系统记录1次警告
- 警告次数达到5次时，系统自动强制提交试卷
- 所有警告记录都会保存到考试记录中，教师可查看

## 常见问题

### Q1: 数据库连接失败怎么办？
A: 请检查：
1. MySQL服务是否启动
2. 账号密码是否正确
3. 数据库 `online_exam` 是否已创建
4. 防火墙是否拦截了3306端口

### Q2: 页面显示乱码怎么办？
A: 请确保：
1. 数据库字符集为 `utf8mb4`
2. 数据库连接字符串包含 `charset=utf8mb4`
3. 浏览器编码设置为UTF-8

### Q3: Excel导入失败怎么办？
A: 请检查：
1. Excel格式是否为 `.xlsx` 格式
2. 列名是否与模板一致
3. 题型、难度等枚举值是否正确
4. 必填列是否为空

### Q4: 如何修改系统名称？
A: 打开 `app/__init__.py`，修改：
```python
@app.context_processor
def inject_global_vars():
    return {
        'system_name': '你的系统名称',  # 修改这里
        'system_version': 'v1.0.0'
    }
```

### Q5: 如何修改防作弊参数？
A: 打开 `config.py`，修改：
```python
ANTI_CHEAT = {
    'max_cheat_count': 5,      # 最大警告次数
    'detect_tab_switch': True, # 检测切屏
    'detect_copy_paste': True, # 检测复制
    'detect_fullscreen': True, # 检测全屏
}
```

## 技术支持

如有问题，请检查：
1. 控制台输出的错误信息
2. 浏览器开发者工具的Network请求
3. MySQL错误日志

## 许可证

MIT License
