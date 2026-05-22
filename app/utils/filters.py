def register_filters(app):
    @app.template_filter('datetime_format')
    def datetime_format(value, format='%Y-%m-%d %H:%M:%S'):
        if value is None:
            return ''
        return value.strftime(format)
    
    @app.template_filter('question_type')
    def question_type_filter(type_str):
        type_names = {
            'single': '单选题',
            'multiple': '多选题',
            'judge': '判断题',
            'fill': '填空题',
            'essay': '问答题'
        }
        return type_names.get(type_str, '未知')
    
    @app.template_filter('difficulty')
    def difficulty_filter(difficulty):
        difficulty_names = {
            'easy': '简单',
            'medium': '中等',
            'hard': '困难'
        }
        return difficulty_names.get(difficulty, '未知')
    
    @app.template_filter('difficulty_name')
    def difficulty_name_filter(difficulty):
        difficulty_names = {
            'easy': '简单',
            'medium': '中等',
            'hard': '困难'
        }
        return difficulty_names.get(difficulty, '未知')
    
    @app.template_filter('difficulty_color')
    def difficulty_color_filter(difficulty):
        colors = {
            'easy': 'success',
            'medium': 'warning',
            'hard': 'danger'
        }
        return colors.get(difficulty, 'secondary')
    
    @app.template_filter('exam_status')
    def exam_status_filter(status):
        status_names = {
            'draft': '草稿',
            'published': '已发布',
            'ended': '已结束'
        }
        return status_names.get(status, '未知')
    
    @app.template_filter('exam_status_color')
    def exam_status_color_filter(status):
        colors = {
            'draft': 'secondary',
            'published': 'success',
            'ended': 'danger'
        }
        return colors.get(status, 'secondary')
    
    @app.template_filter('role_name')
    def role_name_filter(role):
        role_names = {
            'student': '学生',
            'teacher': '教师',
            'admin': '管理员'
        }
        return role_names.get(role, '未知')
    
    @app.template_filter('role_color')
    def role_color_filter(role):
        colors = {
            'student': 'primary',
            'teacher': 'success',
            'admin': 'danger'
        }
        return colors.get(role, 'secondary')
    
    @app.template_filter('score_color')
    def score_color_filter(score, pass_score=60):
        if score >= pass_score:
            return 'success'
        elif score >= pass_score * 0.8:
            return 'warning'
        else:
            return 'danger'
    
    @app.template_filter('format_duration')
    def format_duration_filter(seconds):
        if seconds is None:
            return '0分0秒'
        minutes = seconds // 60
        secs = seconds % 60
        if minutes >= 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f'{hours}时{minutes}分{secs}秒'
        return f'{minutes}分{secs}秒'
    
    @app.template_filter('truncate')
    def truncate_filter(text, length=50):
        if text is None:
            return ''
        if len(text) <= length:
            return text
        return text[:length] + '...'
    
    @app.template_filter('yes_no')
    def yes_no_filter(value):
        return '是' if value else '否'
    
    @app.template_filter('status_badge')
    def status_badge_filter(status):
        if status == 1:
            return '<span class="badge bg-success">正常</span>'
        else:
            return '<span class="badge bg-danger">禁用</span>'
    
    @app.template_filter('pass_badge')
    def pass_badge_filter(is_pass):
        if is_pass == 1:
            return '<span class="badge bg-success">及格</span>'
        else:
            return '<span class="badge bg-danger">不及格</span>'
    
    @app.template_filter('question_type_name')
    def question_type_name_filter(type_str):
        type_names = {
            'single': '单选题',
            'multiple': '多选题',
            'judge': '判断题',
            'fill': '填空题',
            'essay': '问答题'
        }
        return type_names.get(type_str, '未知')
    
    @app.template_filter('question_type_color')
    def question_type_color_filter(type_str):
        colors = {
            'single': 'primary',
            'multiple': 'info',
            'judge': 'secondary',
            'fill': 'warning',
            'essay': 'dark'
        }
        return colors.get(type_str, 'secondary')
    
    @app.template_filter('duration_format')
    def duration_format_filter(seconds):
        if seconds is None:
            return '0分0秒'
        minutes = seconds // 60
        secs = seconds % 60
        if minutes >= 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f'{hours}时{minutes}分{secs}秒'
        return f'{minutes}分{secs}秒'
