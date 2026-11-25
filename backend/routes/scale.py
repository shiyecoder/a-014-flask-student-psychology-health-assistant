# -*- coding: utf-8 -*-
"""量表相关路由 - 量表管理 + 测评"""
from flask import Blueprint, request
from models import db, Scale, ScaleQuestion, Assessment, Alert, AlertConfig, Notification
from utils.auth import login_required, admin_required
from utils.response import success, error, page_response
import json

bp = Blueprint('scale', __name__)


@bp.route('/list', methods=['GET'])
@login_required
def scale_list():
    """获取量表列表（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    name = request.args.get('name', '')
    status = request.args.get('status', type=int)

    query = Scale.query
    if name:
        query = query.filter(Scale.name.like(f'%{name}%'))
    if status is not None:
        query = query.filter_by(status=status)
    query = query.order_by(Scale.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/<int:scale_id>', methods=['GET'])
@login_required
def get_scale(scale_id):
    """获取量表详情（含题目）"""
    scale = Scale.query.get(scale_id)
    if not scale:
        return error('量表不存在', 404)
    questions = ScaleQuestion.query.filter_by(scale_id=scale_id).order_by(ScaleQuestion.question_no).all()
    data = scale.to_dict()
    data['questions'] = [q.to_dict() for q in questions]
    return success(data)


@bp.route('/create', methods=['POST'])
@bp.route('/', methods=['POST'], strict_slashes=False)
@admin_required
def create_scale():
    """创建量表（管理员）"""
    data = request.get_json()
    scale = Scale(
        name=data.get('name', ''),
        description=data.get('description', ''),
        question_count=data.get('questionCount', 0),
        estimated_time=data.get('estimatedTime', 0),
        status=data.get('status', 1)
    )
    db.session.add(scale)
    db.session.commit()
    return success(scale.to_dict(), '创建成功')


@bp.route('/<int:scale_id>', methods=['PUT'])
@admin_required
def update_scale(scale_id):
    """更新量表（管理员）"""
    scale = Scale.query.get(scale_id)
    if not scale:
        return error('量表不存在', 404)
    data = request.get_json()
    scale.name = data.get('name', scale.name)
    scale.description = data.get('description', scale.description)
    scale.question_count = data.get('questionCount', scale.question_count)
    scale.estimated_time = data.get('estimatedTime', scale.estimated_time)
    scale.status = data.get('status', scale.status)
    db.session.commit()
    return success(scale.to_dict(), '更新成功')


@bp.route('/<int:scale_id>', methods=['DELETE'])
@admin_required
def delete_scale(scale_id):
    """删除量表（管理员）"""
    scale = Scale.query.get(scale_id)
    if not scale:
        return error('量表不存在', 404)
    Assessment.query.filter_by(scale_id=scale_id).delete()
    ScaleQuestion.query.filter_by(scale_id=scale_id).delete()
    db.session.delete(scale)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/<int:scale_id>/questions', methods=['GET'])
@login_required
def get_questions(scale_id):
    """获取量表题目"""
    questions = ScaleQuestion.query.filter_by(scale_id=scale_id).order_by(ScaleQuestion.question_no).all()
    return success([q.to_dict() for q in questions])


@bp.route('/<int:scale_id>/questions', methods=['POST'])
@bp.route('/<int:scale_id>/question', methods=['POST'])
@admin_required
def save_questions(scale_id):
    """保存量表题目（管理员）"""
    scale = Scale.query.get(scale_id)
    if not scale:
        return error('量表不存在', 404)
    data = request.get_json()
    if 'questions' not in data and data.get('content'):
        raw_options = data.get('options', data.get('optionList', []))
        if isinstance(raw_options, str):
            try:
                raw_options = json.loads(raw_options)
            except Exception:
                raw_options = []
        question_no = data.get('sortOrder') or data.get('questionNo') or (ScaleQuestion.query.filter_by(scale_id=scale_id).count() + 1)
        sq = ScaleQuestion(
            scale_id=scale_id,
            question_no=question_no,
            content=data.get('content', ''),
            options=json.dumps(raw_options, ensure_ascii=False),
            factor=data.get('factor', '')
        )
        db.session.add(sq)
        scale.question_count = ScaleQuestion.query.filter_by(scale_id=scale_id).count() + 1
        db.session.commit()
        return success(sq.to_dict(), '保存成功')
    questions = data.get('questions', [])

    # 删除旧题目
    ScaleQuestion.query.filter_by(scale_id=scale_id).delete()
    # 添加新题目
    for i, q in enumerate(questions):
        sq = ScaleQuestion(
            scale_id=scale_id, question_no=i + 1,
            content=q.get('content', ''),
            options=json.dumps(q.get('options', []), ensure_ascii=False),
            factor=q.get('factor', '')
        )
        db.session.add(sq)

    scale.question_count = len(questions)
    db.session.commit()
    return success(msg='保存成功')


@bp.route('/question/<int:question_id>', methods=['PUT'])
@admin_required
def update_question(question_id):
    """更新单个题目（管理员）"""
    question = ScaleQuestion.query.get(question_id)
    if not question:
        return error('题目不存在', 404)
    data = request.get_json()
    raw_options = data.get('options', data.get('optionList'))
    if isinstance(raw_options, str):
        try:
            raw_options = json.loads(raw_options)
        except Exception:
            raw_options = []
    question.content = data.get('content', question.content)
    question.question_no = data.get('sortOrder', data.get('questionNo', question.question_no))
    if raw_options is not None:
        question.options = json.dumps(raw_options, ensure_ascii=False)
    question.factor = data.get('factor', question.factor)
    db.session.commit()
    return success(question.to_dict(), '更新成功')


@bp.route('/question/<int:question_id>', methods=['DELETE'])
@admin_required
def delete_question(question_id):
    """删除单个题目（管理员）"""
    question = ScaleQuestion.query.get(question_id)
    if not question:
        return error('题目不存在', 404)
    scale_id = question.scale_id
    db.session.delete(question)
    db.session.flush()
    remaining = ScaleQuestion.query.filter_by(scale_id=scale_id).order_by(ScaleQuestion.question_no, ScaleQuestion.id).all()
    for index, item in enumerate(remaining, start=1):
        item.question_no = index
    scale = Scale.query.get(scale_id)
    if scale:
        scale.question_count = len(remaining)
    db.session.commit()
    return success(msg='删除成功')


@bp.route('/<int:scale_id>/submit', methods=['POST'])
@login_required
def submit_assessment(scale_id):
    """提交测评"""
    scale = Scale.query.get(scale_id)
    if not scale:
        return error('量表不存在', 404)

    data = request.get_json()
    answers = data.get('answers', {})
    if isinstance(answers, list):
        normalized_answers = {}
        for item in answers:
            question_key = item.get('questionNo', item.get('questionId'))
            if question_key is None:
                continue
            normalized_answers[str(question_key)] = item.get('answer', item.get('value', 0))
        answers = normalized_answers

    # 计算总分和因子分
    questions = ScaleQuestion.query.filter_by(scale_id=scale_id).all()
    total_score = 0
    factor_scores = {}
    for q in questions:
        answer_val = answers.get(str(q.question_no), answers.get(str(q.id), 0))
        if isinstance(answer_val, (int, float)):
            total_score += answer_val
            if q.factor:
                factor_scores.setdefault(q.factor, []).append(answer_val)

    # 计算因子平均分
    for factor in factor_scores:
        vals = factor_scores[factor]
        factor_scores[factor] = round(sum(vals) / len(vals), 2) if vals else 0

    # 生成报告
    report = _generate_report(scale.name, total_score, factor_scores, len(questions))

    assessment = Assessment(
        user_id=request.user_id, scale_id=scale_id,
        answers=json.dumps(answers), total_score=total_score,
        factor_scores=json.dumps(factor_scores, ensure_ascii=False),
        report=report
    )
    db.session.add(assessment)
    db.session.commit()
    _check_assessment_alert(scale, assessment)
    return success(assessment.to_dict(), '提交成功')


def _check_assessment_alert(scale, assessment):
    """测评完成后触发预警检查"""
    if not assessment.report:
        return
    if 'SCL' in scale.name:
        threshold_cfg = AlertConfig.query.filter_by(config_key='scl90_threshold').first()
        threshold = float(threshold_cfg.config_value) if threshold_cfg and threshold_cfg.config_value else None
        avg_score = assessment.total_score / max(scale.question_count or 1, 1)
        should_alert = threshold is not None and avg_score >= threshold
        reason = f'{scale.name} 平均分 {avg_score:.2f}，超过阈值 {threshold:.2f}' if should_alert else ''
    elif 'SDS' in scale.name:
        threshold_cfg = AlertConfig.query.filter_by(config_key='sds_threshold').first()
        threshold = float(threshold_cfg.config_value) if threshold_cfg and threshold_cfg.config_value else None
        sds_score = assessment.total_score * 1.25 if (scale.question_count or 0) == 20 else assessment.total_score
        should_alert = threshold is not None and sds_score >= threshold
        reason = f'{scale.name} 指数 {sds_score:.2f}，超过阈值 {threshold:.2f}' if should_alert else ''
    else:
        should_alert = '中度' in assessment.report or '重度' in assessment.report
        reason = assessment.report.split('\n', 1)[0] if should_alert else ''
    if not should_alert:
        return
    existing = Alert.query.filter_by(student_id=assessment.user_id, alert_type='assessment', status='active').first()
    if existing:
        return
    alert_level = 'urgent' if '重度' in assessment.report else 'important'
    db.session.add(Alert(
        student_id=assessment.user_id,
        alert_type='assessment',
        alert_level=alert_level,
        reason=reason,
        status='active'
    ))
    db.session.add(Notification(
        user_id=assessment.user_id,
        title='测评结果提醒',
        content='系统检测到你的测评结果需要额外关注，建议及时查看报告并预约咨询师。',
        type='alert'
    ))
    db.session.commit()


def _generate_report(scale_name, total_score, factor_scores, question_count):
    """生成测评报告"""
    avg = total_score / question_count if question_count > 0 else 0
    if 'SCL' in scale_name:
        if avg < 1.5:
            level = '正常'
            desc = '您的心理健康状况良好，请继续保持。'
        elif avg < 2.5:
            level = '轻度'
            desc = '您存在轻度心理困扰，建议关注自身情绪变化，适当放松。'
        elif avg < 3.5:
            level = '中度'
            desc = '您存在中度心理问题，建议寻求专业心理咨询帮助。'
        else:
            level = '重度'
            desc = '您存在较严重的心理问题，强烈建议尽快预约心理咨询师。'
    elif 'SDS' in scale_name:
        index = total_score * 1.25 if question_count == 20 else total_score
        if index < 53:
            level = '正常'
            desc = '您尚无抑郁倾向，请继续保持良好心态。'
        elif index < 63:
            level = '轻度抑郁'
            desc = '您存在轻度抑郁倾向，建议多与朋友交流，保持规律作息。'
        elif index < 73:
            level = '中度抑郁'
            desc = '您存在中度抑郁倾向，建议及时寻求心理咨询师帮助。'
        else:
            level = '重度抑郁'
            desc = '您存在重度抑郁倾向，强烈建议立即联系专业心理咨询师。'
    else:
        level = '已完成'
        desc = f'测评总分: {total_score}，平均分: {round(avg, 2)}。'

    return f'评估等级: {level}\n{desc}'


@bp.route('/assessment/list', methods=['GET'])
@bp.route('/assessment/history', methods=['GET'])
@login_required
def assessment_list():
    """获取测评历史（分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('perPage', 10, type=int)
    user_id = request.args.get('userId', request.user_id, type=int)

    # 咨询师和管理员可以查看其他人的记录
    if request.user_role in ('admin', 'counselor'):
        target_user_id = user_id
    else:
        target_user_id = request.user_id

    query = Assessment.query.filter_by(user_id=target_user_id).order_by(Assessment.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return page_response(pagination.items, pagination.total, page, per_page)


@bp.route('/assessment/<int:assessment_id>', methods=['GET'])
@login_required
def get_assessment(assessment_id):
    """获取测评报告详情"""
    assessment = Assessment.query.get(assessment_id)
    if not assessment:
        return error('记录不存在', 404)
    if request.user_role == 'student' and assessment.user_id != request.user_id:
        return error('无权查看', 403)
    return success(assessment.to_dict())
