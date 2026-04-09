from flask import Blueprint, request, jsonify
from models.asset import Asset
from utils.token_utils import token_required
from utils.db_utils import db_session
import logging

logger = logging.getLogger(__name__)
asset_bp = Blueprint('asset', __name__, url_prefix='/api/asset')

@asset_bp.route('/list', methods=['GET'])
@token_required
def get_asset_list(user_id):
    """获取资产列表"""
    page = int(request.args.get('page', 1))
    size = int(request.args.get('size', 10))
    asset_name = request.args.get('asset_name')
    asset_type = request.args.get('asset_type')
    status = request.args.get('status')
    
    with db_session() as session:
        query = session.query(Asset)
        
        if asset_name:
            query = query.filter(Asset.asset_name.like(f'%{asset_name}%'))
        if asset_type:
            query = query.filter(Asset.asset_type == asset_type)
        if status is not None:
            query = query.filter(Asset.status == (status == 'true'))
        
        total = query.count()
        assets = query.order_by(Asset.create_time.desc()).offset((page-1)*size).limit(size).all()
        asset_list = [asset.to_dict() for asset in assets]
        
        return jsonify({
            'code': 200,
            'data': {
                'total': total,
                'list': asset_list,
                'page': page,
                'size': size
            },
            'msg': 'success'
        })

@asset_bp.route('/create', methods=['POST'])
@token_required
def create_asset(user_id):
    """创建资产"""
    data = request.get_json()
    asset_name = data.get('asset_name')
    asset_type = data.get('asset_type')
    
    if not asset_name or not asset_type:
        return jsonify({'code': 400, 'msg': '资产名称和类型不能为空'}), 400
    
    with db_session() as session:
        asset = Asset(
            asset_name=asset_name,
            asset_type=asset_type,
            version=data.get('version'),
            deploy_location=data.get('deploy_location'),
            ip_address=data.get('ip_address'),
            status=data.get('status', True),
            create_user_id=user_id
        )
        session.add(asset)
        
        logger.info(f"用户 {user_id} 创建资产 {asset_name}")
        return jsonify({
            'code': 200,
            'data': {'id': asset.id},
            'msg': '创建成功'
        })

@asset_bp.route('/<int:asset_id>', methods=['GET'])
@token_required
def get_asset_detail(user_id, asset_id):
    """获取资产详情"""
    with db_session() as session:
        asset = session.query(Asset).get(asset_id)
        if not asset:
            return jsonify({'code': 404, 'msg': '资产不存在'}), 404
        
        return jsonify({
            'code': 200,
            'data': asset.to_dict(),
            'msg': 'success'
        })

@asset_bp.route('/update/<int:asset_id>', methods=['PUT'])
@token_required
def update_asset(user_id, asset_id):
    """更新资产"""
    data = request.get_json()
    
    with db_session() as session:
        asset = session.query(Asset).get(asset_id)
        if not asset:
            return jsonify({'code': 404, 'msg': '资产不存在'}), 404
        
        asset.asset_name = data.get('asset_name', asset.asset_name)
        asset.asset_type = data.get('asset_type', asset.asset_type)
        asset.version = data.get('version', asset.version)
        asset.deploy_location = data.get('deploy_location', asset.deploy_location)
        asset.ip_address = data.get('ip_address', asset.ip_address)
        asset.status = data.get('status', asset.status)
        
        logger.info(f"用户 {user_id} 更新资产 {asset.asset_name}")
        return jsonify({'code': 200, 'data': asset.to_dict(), 'msg': '更新成功'})

@asset_bp.route('/delete/<int:asset_id>', methods=['DELETE'])
@token_required
def delete_asset(user_id, asset_id):
    """删除资产"""
    with db_session() as session:
        asset = session.query(Asset).get(asset_id)
        if not asset:
            return jsonify({'code': 404, 'msg': '资产不存在'}), 404
        
        # 检查是否有关联工单
        from models.workorder import WorkOrder
        has_workorder = session.query(WorkOrder).filter_by(asset_id=asset_id).first()
        if has_workorder:
            return jsonify({'code': 400, 'msg': '该资产关联有工单，无法删除'}), 400
        
        session.delete(asset)
        logger.info(f"用户 {user_id} 删除资产 {asset.asset_name}")
        return jsonify({'code': 200, 'msg': '删除成功'})