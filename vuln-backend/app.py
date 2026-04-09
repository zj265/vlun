import os
import traceback
from datetime import timedelta, datetime  # 新增：导入标准datetime模块
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# ===================== 1. 环境变量与配置加载 =====================
load_dotenv()  # 加载.env文件
db = SQLAlchemy()  # 初始化数据库实例
jwt = JWTManager()  # 初始化JWT

# 配置类（整合之前的Config，适配SQLite）
class Config:
    # SQLite数据库配置
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'vuln.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # 开发时可设为True查看SQL
    
    # JWT配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'vuln-db-2025')
    JWT_SECRET_KEY = SECRET_KEY
    JWT_EXPIRE_HOURS = int(os.getenv('JWT_EXPIRE_HOURS', 24))
    
    # 其他配置（保留原有）
    SCHEDULER_API_ENABLED = True
    SCHEDULER_TIMEZONE = 'Asia/Shanghai'
    NVD_API_URL = 'https://services.nvd.nist.gov/rest/json/cves/2.0'
    NVD_REQUEST_INTERVAL = 6
    NVD_RESULTS_PER_PAGE = 100
    CNVD_API_URL = 'https://www.cnvd.org.cn/api/v3/vulnerabilities'
    CNVD_API_KEY = os.getenv('CNVD_API_KEY', '')
    SMTP_CONFIG = {
        'server': os.getenv('SMTP_SERVER', 'smtp.qq.com'),
        'port': int(os.getenv('SMTP_PORT', 587)),
        'user': os.getenv('SMTP_USER', '2216651846@qq.com'),
        'pass': os.getenv('SMTP_PASS', 'your_email_auth_code')
    }
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/vuln_platform.log'
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# ===================== 2. 用户模型（修复时间字段赋值问题） =====================
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=True)  # 前端传递email，保留nullable=True
    role = db.Column(db.String(20), nullable=False, default='user')
    status = db.Column(db.Boolean, default=True)
    # 修复：使用datetime.utcnow()/datetime.now()赋值，而非os.popen('date')
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'status': self.status,
            # 修复：增加判空，避免datetime为None时报错
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else ''
        }

# ===================== 3. 核心API接口（优化参数校验与日志） =====================
def register_api_routes(app):
    """注册所有API路由"""
    
    # -------------------- 3.1 注册接口（匹配前端 /api/register，优化日志与校验） --------------------
    @app.route('/api/register', methods=['POST'])
    def register():
        try:
            # 新增：校验请求是否为JSON格式
            if not request.is_json:
                app.logger.error("注册请求：非JSON格式")
                return jsonify({'code': 415, 'msg': '请求格式错误，请使用application/json'}), 415
            
            data = request.get_json()
            username = data.get('username', '').strip()
            password = data.get('password', '')
            email = data.get('email', '').strip()  # 增加strip()，去除前后空格

            app.logger.info(f"收到注册请求：用户名={username}，邮箱={email}")

            # 参数校验
            if not username or not password:
                app.logger.warning(f"注册失败：用户名或密码为空")
                return jsonify({'code': 400, 'msg': '用户名和密码不能为空'}), 400
            
            # 检查用户名是否存在
            if User.query.filter_by(username=username).first():
                app.logger.warning(f"注册失败：用户名{username}已存在")
                return jsonify({'code': 400, 'msg': '用户名已存在'}), 400
            
            # 检查邮箱是否存在（若传递了邮箱）
            if email and User.query.filter_by(email=email).first():
                app.logger.warning(f"注册失败：邮箱{email}已存在")
                return jsonify({'code': 400, 'msg': '邮箱已存在'}), 400
            
            # 创建用户并加密密码
            new_user = User(username=username, email=email)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()

            app.logger.info(f"注册成功：用户名{username}")
            return jsonify({
                'code': 200,
                'msg': '注册成功，请登录',
                'data': {'username': username}
            }), 200
        except Exception as e:
            db.session.rollback()
            error_msg = f"注册失败：{str(e)}\n{traceback.format_exc()}"
            app.logger.error(error_msg)
            return jsonify({'code': 500, 'msg': f'注册失败：{str(e)}'}), 500

    # -------------------- 3.2 登录接口（匹配前端 /api/login，精准返回401原因） --------------------
    @app.route('/api/login', methods=['POST'])
    def login():
        try:
            # 新增：校验请求是否为JSON格式
            if not request.is_json:
                app.logger.error("登录请求：非JSON格式")
                return jsonify({'code': 415, 'msg': '请求格式错误，请使用application/json'}), 415
            
            data = request.get_json()
            username = data.get('username', '').strip()
            password = data.get('password', '')

            app.logger.info(f"收到登录请求：用户名={username}")

            # 参数校验
            if not username or not password:
                app.logger.warning(f"登录失败：用户名或密码为空")
                return jsonify({'code': 400, 'msg': '用户名和密码不能为空'}), 401  # 保持401状态码，适配前端判断

            # 查询用户
            user = User.query.filter_by(username=username).first()
            if not user:
                app.logger.warning(f"登录失败：用户名{username}不存在")
                return jsonify({'code': 401, 'msg': '用户名不存在'}), 401
            
            # 校验用户状态
            if not user.status:
                app.logger.warning(f"登录失败：用户名{username}账号已被禁用")
                return jsonify({'code': 401, 'msg': '账号已被禁用'}), 401
            
            # 校验密码
            if not user.check_password(password):
                app.logger.warning(f"登录失败：用户名{username}密码错误")
                return jsonify({'code': 401, 'msg': '密码错误'}), 401
            
            # 生成JWT Token
            expire_time = timedelta(hours=Config.JWT_EXPIRE_HOURS)
            access_token = create_access_token(
                identity=user.id,
                additional_claims={'username': user.username, 'role': user.role},
                expires_delta=expire_time
            )

            app.logger.info(f"登录成功：用户名{username}")
            return jsonify({
                'code': 200,
                'msg': '登录成功',
                'data': {
                    'token': access_token,
                    'userInfo': user.to_dict()  # 前端需要userInfo字段，保持一致
                }
            }), 200
        except Exception as e:
            error_msg = f"登录失败：{str(e)}\n{traceback.format_exc()}"
            app.logger.error(error_msg)
            return jsonify({'code': 500, 'msg': f'登录失败：{str(e)}'}), 500

    # -------------------- 3.3 获取用户信息接口（匹配前端 /api/user/info） --------------------
    @app.route('/api/user/info', methods=['GET'])
    @jwt_required()  # 需要Token验证
    def get_user_info():
        try:
            user_id = get_jwt_identity()  # 从Token中获取用户ID
            user = User.query.get(user_id)
            if not user:
                app.logger.warning(f"获取用户信息失败：用户ID{user_id}不存在")
                return jsonify({'code': 404, 'msg': '用户不存在'}), 404
            
            app.logger.info(f"获取用户信息成功：用户ID{user_id}")
            return jsonify({
                'code': 200,
                'msg': '获取用户信息成功',
                'data': user.to_dict()
            }), 200
        except Exception as e:
            error_msg = f"获取用户信息失败：{str(e)}\n{traceback.format_exc()}"
            app.logger.error(error_msg)
            return jsonify({'code': 500, 'msg': f'获取失败：{str(e)}'}), 500

    # -------------------- 3.4 保留原有报表接口（示例） --------------------
    @app.route('/api/report/vulnerability', methods=['GET'])
    @jwt_required()
    def export_vuln_report():
        # 此处保留你原有报表导出逻辑
        return jsonify({'code': 200, 'msg': '报表导出接口待实现'}), 200

    @app.route('/api/report/workorder', methods=['GET'])
    @jwt_required()
    def export_workorder_report():
        # 此处保留你原有报表导出逻辑
        return jsonify({'code': 200, 'msg': '工单报表导出接口待实现'}), 200

# ===================== 4. Flask应用创建与初始化（优化CORS配置） =====================
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 初始化插件
    db.init_app(app)
    jwt.init_app(app)
    # 优化：精准配置CORS，允许前端8080端口跨域，支持带凭证请求
    #CORS(
    #    app,
    #    supports_credentials=True,
    #    origins=["http://localhost:8080", "http://127.0.0.1:8080", "http://192.168.195.141:8080", "http://192.168.1.99:8081"]
    #)
    CORS(app, supports_credentials=True, origins="*")
    
    # 创建数据库表（首次启动自动创建，若表已存在不会重复创建）
    with app.app_context():
        db.create_all()
        app.logger.info("数据库表创建成功")

    # 注册API路由
    register_api_routes(app)

    # 蓝图注册（若有其他蓝图，保留原有逻辑，此处注释仅为示例）
    # from app.api.vuln import vuln_bp
    # app.register_blueprint(vuln_bp, url_prefix='/api/vuln')
    # from app.api.workorder import workorder_bp
    # app.register_blueprint(workorder_bp, url_prefix='/api/workorder')

    return app

# ===================== 5. 启动应用（固定端口5001，匹配前端配置） =====================
if __name__ == '__main__':
    app = create_app()
    # 监听所有地址，端口5001，开启调试模式（开发环境）
    app.run(host='0.0.0.0', port=5001, debug=True)