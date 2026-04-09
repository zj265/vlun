from flask import Blueprint, request, jsonify
from models.workorder import WorkOrder
from models.vulnerability import Vulnerability
from models.asset import Asset
from utils.token_utils import token_required
from utils.db_utils import db_session
import logging

logger = logging.getLogger(__name__)
workorder_bp = Blueprint('workorder', __name__, url_prefix='/api/workorder')

@workorder_bp.route('/list', methods=['GET'])
@token_required
def get_workorder_list(user_id):
    """获取工单列表"""
    page = int(request.args.get('page', 1))
    size = int(request.args.get('size', 10))
    order_no = request.args.get('order_no')
    vuln_id = request.args.get('vuln_id', type=int)
    asset_id = request.args.get('asset_id', type=int)
    status = request.args.get('status')
    priority = request.args.get('priority')
    
    with db_session() as session:
        query = session.query(WorkOrder)
        
        # 普通用户只能看自己创建或分配的工单，管理员可以看所有
        from models.user import User
        user = session.query(User).get(user_id)
        if user.role != 'admin':
            query = query.filter(
                (WorkOrder.create_user_id == user_id) | (WorkOrder.assign_to == user_id)
            )
        
        if order_no:
            query = query.filter(WorkOrder.order_no.like(f'%{order_no}%'))
        if vuln_id:
            query = query.filter(WorkOrder.vuln_id == vuln_id)
        if asset_id:
            query = query.filter(WorkOrder.asset_id == asset_id)
        if status:
            query = query.filter(WorkOrder.status == status)
        if priority:
            query = query.filter(WorkOrder.priority == priority)
        
        total = query.count()
        workorders = query.order_by(WorkOrder.create_time.desc()).offset((page-1)*size).limit(size).all()
        workorder_list = [wo.to_dict() for wo in workorders]
        
        return jsonify({
            'code': 200,
            'data': {
                'total': total,
                'list': workorder_list,
                'page': page,
                'size': size
            },
            'msg': 'success'
        })

@workorder_bp.route('/create', methods=['POST'])
@token_required
def create_workorder(user_id):
    """创建工单"""
    data = request.get_json()
    vuln_id = data.get('vuln_id')
    asset_id = data.get('asset_id')
    
    if not vuln_id or not asset_id:
        return jsonify({'code': 400, 'msg': '漏洞ID和资产ID不能为空'}), 400
    
    with db_session() as session:
        # 检查漏洞和资产是否存在
        vuln = session.query(Vulnerability).get(vuln_id)
        asset = session.query(Asset).get(asset_id)
        if not vuln:
            return jsonify({'code': 404, 'msg': '漏洞不存在'}), 404
        if not asset:
            return jsonify({'code': 404, 'msg': '资产不存在'}), 404
        
        # 创建工单
        wo = WorkOrder(
            vuln_id=vuln_id,
            asset_id=asset_id,
            assign_to=data.get('assign_to'),
            status=data.get('status', 'pending'),
            priority=data.get('priority', 'medium'),
            description=data.get('description'),
            create_user_id=user_id
        )
        # 生成工单编号
        wo.order_no = wo.generate_order_no()
        session.add(wo)
        
        logger.info(f"用户 {user_id} 创建工单 {wo.order_no}")
        return jsonify({
            'code': 200,
            'data': {'id': wo.id, 'order_no': wo.order_no},
            'msg': '创建成功'
        })

@workorder_bp.route('/update/<int:wo_id>', methods=['PUT'])
@token_required
def update_workorder(user_id, wo_id):
    """更新工单"""
    data = request.get_json()
    
    with db_session() as session:
        wo = session.query(WorkOrder).get(wo_id)
        if not wo:
            return jsonify({'code': 404, 'msg': '工单不存在'}), 404
        
        # 检查权限：创建人、被分配人、管理员可以更新
        from models.user import User
        user = session.query(User).get(user_id)
        if user.role != 'admin' and wo.create_user_id != user_id and wo.assign_to != user_id:
            return jsonify({'code': 403, 'msg': '无权限更新此工单'}), 403
        
        # 更新字段
        wo.assign_to = data.get('assign_to', wo.assign_to)
        wo.status = data.get('status', wo.status)
        wo.priority = data.get('priority', wo.priority)
        wo.description = data.get('description', wo.description)
        wo.repair_result = data.get('repair_result', wo.repair_result)
        
        logger.info(f"用户 {user_id} 更新工单 {wo.order_no} 状态为 {wo.status}")
        return jsonify({
            'code': 200,
            'data': wo.to_dict(),
            'msg': '更新成功'
        })

@workorder_bp.route('/<int:wo_id>', methods=['GET'])
@token_required
def get_workorder_detail(user_id, wo_id):
    """获取工单详情"""
    with db_session() as session:
        wo = session.query(WorkOrder).get(wo_id)
        if not wo:
            return jsonify({'code': 404, 'msg': '工单不存在'}), 404
        
        # 检查权限
        from models.user import User
        user = session.query(User).get(user_id)
        if user.role != 'admin' and wo.create_user_id != user_id and wo.assign_to != user_id:
            return jsonify({'code': 403, 'msg': '无权限查看此工单'}), 403
        
        return jsonify({
            'code': 200,
            'data': wo.to_dict(),
            'msg': 'success'
        })