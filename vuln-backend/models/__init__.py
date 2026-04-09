from flask import Config, Flask
from flask_sqlalchemy import SQLAlchemy

# 初始化数据库
db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    # 确保创建表（首次启动）
    with app.app_context():
        db.create_all()
    return app
# 导入所有模型
from models.vulnerability import Vulnerability
from models.asset import Asset
from models.subscription import Subscription
from models.workorder import WorkOrder
from models.user import User