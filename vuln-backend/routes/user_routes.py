from flask import Blueprint, request, jsonify
from models.user import User
from utils.token_utils import generate_token
from utils.db_utils import db_session
import logging

logger = logging.getLogger(__name__)
user_bp = Blueprint('user', __name__, url_prefix='/api/user')

@user_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'}), 400
    
    with db_session() as session:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return jsonify({'code': 404, 'msg': '用户不存在'}), 404
        
        if not user.status:
            return jsonify({'code': 403, 'msg': '用户已被禁用'}), 403
        
        if not user.check_password(password):
            return jsonify({'code': 401, 'msg': '密码错误'}), 401
        
        # 生成Token
        token = generate_token(user.id)
        logger.info(f"用户 {username} 登录成功")
        
        return jsonify({
            'code': 200,
            'data': {
                'token': token,
                'user': user.to_dict()
            },
            'msg': '登录成功'
        })

@user_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    
    if not username or not password:
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'}), 400
    
    with db_session() as session:
        # 检查用户名是否已存在
        existing_user = session.query(User).filter_by(username=username).first()
        if existing_user:
            return jsonify({'code': 409, 'msg': '用户名已存在'}), 409
        
        # 创建新用户
        user = User(
            username=username,
            email=email,
            role='user'
        )
        user.set_password(password)
        session.add(user)
        
        logger.info(f"新用户 {username} 注册成功")
        return jsonify({
            'code': 200,
            'data': {'id': user.id},
            'msg': '注册成功'
        })

@user_bp.route('/info', methods=['GET'])
def get_user_info():
    """获取当前用户信息"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    from utils.token_utils import verify_token
    user_id = verify_token(token)
    
    if not user_id:
        return jsonify({'code': 401, 'msg': 'Token无效'}), 401
    
    with db_session() as session:
        user = session.query(User).get(user_id)
        if not user:
            return jsonify({'code': 404, 'msg': '用户不存在'}), 404
        
        return jsonify({
            'code': 200,
            'data': user.to_dict(),
            'msg': 'success'
        })