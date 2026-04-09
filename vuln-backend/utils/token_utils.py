import jwt
import time
from datetime import datetime, timedelta
from flask import request, jsonify
from functools import wraps
from config import Config
from models.user import User
import logging

logger = logging.getLogger(__name__)

def generate_token(user_id):
    """生成JWT Token"""
    expire_time = datetime.now() + timedelta(hours=Config.JWT_EXPIRE_HOURS)
    payload = {
        'user_id': user_id,
        'exp': expire_time,
        'iat': datetime.now()
    }
    token = jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')
    return token

def verify_token(token):
    """验证Token"""
    try:
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
        user_id = payload.get('user_id')
        # 检查用户是否存在
        user = User.query.get(user_id)
        if not user:
            return None
        return user_id
    except jwt.ExpiredSignatureError:
        logger.warning("Token已过期")
        return None
    except jwt.InvalidTokenError:
        logger.warning("无效的Token")
        return None

def token_required(f):
    """Token验证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # 从请求头获取Token
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'code': 401, 'msg': '请先登录'}), 401
        
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'code': 401, 'msg': 'Token无效或已过期'}), 401
        
        # 将user_id传入视图函数
        kwargs['user_id'] = user_id
        return f(*args, **kwargs)
    return decorated