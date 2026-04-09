from flask import Blueprint, request, jsonify
from models.subscription import Subscription
from utils.token_utils import token_required
from utils.db_utils import db_session
import logging

logger = logging.getLogger(__name__)
sub_bp = Blueprint('subscription', __name__, url_prefix='/api/subscription')

@sub_bp.route('/list', methods=['GET'])
@token_required
def get_sub_list(user_id):
    """获取订阅规则列表"""
    page = int(request.args.get('page', 1))
    size = int(request.args.get('size', 10))
    sub_name = request.args.get('sub_name')
    status = request.args.get('status')
    
    with db_session() as session:
        query = session.query(Subscription).filter_by(user_id=user_id)
        
        if sub_name:
            query = query.filter(Subscription.sub_name.like(f'%{sub_name}%'))
        if status is not None:
            query = query.filter(Subscription.status == (status == 'true'))
        
        total = query.count()
        subs = query.order_by(Subscription.create_time.desc()).offset((page-1)*size).limit(size).all()
        sub_list = [sub.to_dict() for sub in subs]
        
        return jsonify({
            'code': 200,
            'data': {
                'total': total,
                'list': sub_list,
                'page': page,
                'size': size
            },
            'msg': 'success'
        })

@sub_bp.route('/create', methods=['POST'])
@token_required
def create_sub(user_id):
    """创建订阅规则"""
    data = request.get_json()
    sub_name = data.get('sub_name')
    
    if not sub_name:
        return jsonify({'code': 400, 'msg': '订阅名称不能为空'}), 400
    
    with db_session() as session:
        sub = Subscription(
            user_id=user_id,
            sub_name=sub_name,
            vuln_type=data.get('vuln_type'),
            min_cvss_score=data.get('min_cvss_score', 0.0),
            max_cvss_score=data.get('max_cvss_score', 10.0),
            affect_asset_ids=data.get('affect_asset_ids'),
            notify_way=data.get('notify_way', 'email'),
            notify_frequency=data.get('notify_frequency', 'real_time'),
            status=data.get('status', True)
        )
        session.add(sub)
        
        logger.info(f"用户 {user_id} 创建订阅规则 {sub_name}")
        return jsonify({
            'code': 200,
            'data': {'id': sub.id},
            'msg': '创建成功'
        })

@sub_bp.route('/update/<int:sub_id>', methods=['PUT'])
@token_required
def update_sub(user_id, sub_id):
    """更新订阅规则"""
    data = request.get_json()
    
    with db_session() as session:
        sub = session.query(Subscription).filter_by(id=sub_id, user_id=user_id).first()
        if not sub:
            return jsonify({'code': 404, 'msg': '订阅规则不存在'}), 404
        
        sub.sub_name = data.get('sub_name', sub.sub_name)
        sub.vuln_type = data.get('vuln_type', sub.vuln_type)
        sub.min_cvss_score = data.get('min_cvss_score', sub.min_cvss_score)
        sub.max_cvss_score = data.get('max_cvss_score', sub.max_cvss_score)
        sub.affect_asset_ids = data.get('affect_asset_ids', sub.affect_asset_ids)
        sub.notify_way = data.get('notify_way', sub.notify_way)
        sub.notify_frequency = data.get('notify_frequency', sub.notify_frequency)
        sub.status = data.get('status', sub.status)
        
        logger.info(f"用户 {user_id} 更新订阅规则 {sub.sub_name}")
        return jsonify({'code': 200, 'data': sub.to_dict(), 'msg': '更新成功'})

@sub_bp.route('/delete/<int:sub_id>', methods=['DELETE'])
@token_required
def delete_sub(user_id, sub_id):
    """删除订阅规则"""
    with db_session() as session:
        sub = session.query(Subscription).filter_by(id=sub_id, user_id=user_id).first()
        if not sub:
            return jsonify({'code': 404, 'msg': '订阅规则不存在'}), 404
        
        session.delete(sub)
        logger.info(f"用户 {user_id} 删除订阅规则 {sub.sub_name}")
        return jsonify({'code': 200, 'msg': '删除成功'})