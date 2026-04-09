from flask import Blueprint, request, jsonify
from models.vulnerability import Vulnerability
from utils.token_utils import token_required
from utils.db_utils import db_session
import logging

logger = logging.getLogger(__name__)
vuln_bp = Blueprint('vuln', __name__, url_prefix='/api/vulnerability')

@vuln_bp.route('/list', methods=['GET'])
@token_required
def get_vuln_list(user_id):
    """获取漏洞列表（分页+筛选）"""
    # 获取分页参数
    page = int(request.args.get('page', 1))
    size = int(request.args.get('size', 10))
    
    # 获取筛选条件
    cve_id = request.args.get('cve_id')
    cnvd_id = request.args.get('cnvd_id')
    cvss_min = request.args.get('cvss_min', type=float)
    cvss_max = request.args.get('cvss_max', type=float)
    publish_start = request.args.get('publish_start')
    publish_end = request.args.get('publish_end')
    affect_products = request.args.get('affect_products')
    
    with db_session() as session:
        # 构建查询
        query = session.query(Vulnerability)
        
        # 应用筛选条件
        if cve_id:
            query = query.filter(Vulnerability.cve_id.like(f'%{cve_id}%'))
        if cnvd_id:
            query = query.filter(Vulnerability.cnvd_id.like(f'%{cnvd_id}%'))
        if cvss_min is not None:
            query = query.filter(Vulnerability.cvss_score >= cvss_min)
        if cvss_max is not None:
            query = query.filter(Vulnerability.cvss_score <= cvss_max)
        if publish_start:
            from datetime import datetime
            try:
                start_dt = datetime.strptime(publish_start, '%Y-%m-%d')
                query = query.filter(Vulnerability.publish_time >= start_dt)
            except ValueError:
                return jsonify({'code': 400, 'msg': '发布开始时间格式错误，应为YYYY-MM-DD'}), 400
        if publish_end:
            try:
                end_dt = datetime.strptime(publish_end, '%Y-%m-%d')
                query = query.filter(Vulnerability.publish_time <= end_dt)
            except ValueError:
                return jsonify({'code': 400, 'msg': '发布结束时间格式错误，应为YYYY-MM-DD'}), 400
        if affect_products:
            query = query.filter(Vulnerability.affect_products.like(f'%{affect_products}%'))
        
        # 分页查询
        total = query.count()
        vulns = query.order_by(Vulnerability.publish_time.desc()).offset((page-1)*size).limit(size).all()
        vuln_list = [vuln.to_dict() for vuln in vulns]
        
        return jsonify({
            'code': 200,
            'data': {
                'total': total,
                'list': vuln_list,
                'page': page,
                'size': size
            },
            'msg': 'success'
        })

@vuln_bp.route('/<int:vuln_id>', methods=['GET'])
@token_required
def get_vuln_detail(user_id, vuln_id):
    """获取漏洞详情"""
    with db_session() as session:
        vuln = session.query(Vulnerability).get(vuln_id)
        if not vuln:
            return jsonify({'code': 404, 'msg': '漏洞不存在'}), 404
        
        return jsonify({
            'code': 200,
            'data': vuln.to_dict(),
            'msg': 'success'
        })

@vuln_bp.route('/update/<int:vuln_id>', methods=['PUT'])
@token_required
def update_vuln(user_id, vuln_id):
    """更新漏洞信息"""
    data = request.get_json()
    
    with db_session() as session:
        vuln = session.query(Vulnerability).get(vuln_id)
        if not vuln:
            return jsonify({'code': 404, 'msg': '漏洞不存在'}), 404
        
        # 更新字段
        if 'cnvd_id' in data:
            vuln.cnvd_id = data['cnvd_id']
        if 'repair_solution' in data:
            vuln.repair_solution = data['repair_solution']
        if 'description' in data:
            vuln.description = data['description']
        
        logger.info(f"用户 {user_id} 更新漏洞 {vuln.cve_id} 信息")
        return jsonify({'code': 200, 'data': vuln.to_dict(), 'msg': '更新成功'})