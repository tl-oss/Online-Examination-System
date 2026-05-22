import pandas as pd
from io import BytesIO
from datetime import datetime
from app.models import Question, QuestionCategory, ExamRecord
from app import db

def import_questions_from_excel(file, teacher_id):
    try:
        df = pd.read_excel(file)
        
        required_columns = ['题目类型', '题目内容', '正确答案', '分值']
        for col in required_columns:
            if col not in df.columns:
                return False, f'缺少必要列: {col}'
        
        type_mapping = {
            '单选题': 'single',
            '多选题': 'multiple',
            '判断题': 'judge',
            '填空题': 'fill',
            '问答题': 'essay'
        }
        
        difficulty_mapping = {
            '简单': 'easy',
            '中等': 'medium',
            '困难': 'hard'
        }
        
        success_count = 0
        error_count = 0
        errors = []
        
        for idx, row in df.iterrows():
            try:
                q_type = type_mapping.get(str(row['题目类型']).strip(), 'single')
                difficulty = difficulty_mapping.get(str(row.get('难度', '中等')).strip(), 'medium')
                
                options = None
                if q_type in ['single', 'multiple']:
                    option_cols = ['选项A', '选项B', '选项C', '选项D', '选项E', '选项F']
                    options_dict = {}
                    for col in option_cols:
                        if col in df.columns and pd.notna(row[col]):
                            options_dict[col.replace('选项', '')] = str(row[col]).strip()
                    if options_dict:
                        import json
                        options = json.dumps(options_dict, ensure_ascii=False)
                
                category_name = str(row.get('分类', '未分类')).strip()
                category = QuestionCategory.query.filter_by(name=category_name).first()
                if not category:
                    category = QuestionCategory(name=category_name, description='')
                    db.session.add(category)
                    db.session.flush()
                
                question = Question(
                    category_id=category.id,
                    type=q_type,
                    difficulty=difficulty,
                    question_text=str(row['题目内容']).strip(),
                    options=options,
                    correct_answer=str(row['正确答案']).strip(),
                    analysis=str(row.get('答案解析', '')).strip() if pd.notna(row.get('答案解析')) else '',
                    score=int(row.get('分值', 2)),
                    teacher_id=teacher_id,
                    status=1
                )
                
                db.session.add(question)
                success_count += 1
                
            except Exception as e:
                error_count += 1
                errors.append(f'第{idx + 2}行: {str(e)}')
        
        db.session.commit()
        
        message = f'成功导入 {success_count} 道题目'
        if error_count > 0:
            message += f'，失败 {error_count} 道: {"; ".join(errors)}'
        
        return success_count > 0, message
        
    except Exception as e:
        db.session.rollback()
        return False, f'导入失败: {str(e)}'

def export_questions_to_excel(questions):
    output = BytesIO()
    
    data = []
    for q in questions:
        row = {
            'ID': q.id,
            '分类': q.category.name if q.category else '',
            '题目类型': q.get_type_name(),
            '难度': q.get_difficulty_name(),
            '题目内容': q.question_text,
            '正确答案': q.correct_answer,
            '答案解析': q.analysis or '',
            '分值': q.score,
            '创建时间': q.created_at.strftime('%Y-%m-%d %H:%M:%S') if q.created_at else ''
        }
        
        options = q.get_options_dict()
        if options:
            for key, value in options.items():
                row[f'选项{key}'] = value
        
        data.append(row)
    
    df = pd.DataFrame(data)
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='题库')
        
        worksheet = writer.sheets['题库']
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
    
    output.seek(0)
    return output

def export_records_to_excel(records):
    output = BytesIO()
    
    data = []
    for record in records:
        data.append({
            'ID': record.id,
            '考试名称': record.exam.title if record.exam else '',
            '学号': record.student.student_no if record.student else '',
            '姓名': record.student.real_name if record.student else '',
            '班级': record.student.class_name if record.student else '',
            '总分': record.total_score,
            '得分': record.score,
            '是否及格': '及格' if record.is_pass else '不及格',
            '开始时间': record.start_time.strftime('%Y-%m-%d %H:%M:%S') if record.start_time else '',
            '提交时间': record.submit_time.strftime('%Y-%m-%d %H:%M:%S') if record.submit_time else '',
            '用时(分钟)': round(record.duration / 60, 1) if record.duration else 0,
            '作弊次数': record.cheat_count
        })
    
    df = pd.DataFrame(data)
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='成绩记录')
        
        worksheet = writer.sheets['成绩记录']
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 30)
            worksheet.column_dimensions[column_letter].width = adjusted_width
    
    output.seek(0)
    return output
