from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=True)
    role = db.Column(db.String(20), nullable=False, default='user')  # admin/operator/user
    status = db.Column(db.Boolean, default=True)  # True-启用，False-禁用
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关联关系
    subscriptions = db.relationship('Subscription', backref='user', lazy=True)
    workorders_created = db.relationship('WorkOrder', foreign_keys='WorkOrder.create_user_id', backref='creator', lazy=True)
    workorders_assigned = db.relationship('WorkOrder', foreign_keys='WorkOrder.assign_to', backref='assignee', lazy=True)
    
    def set_password(self, password):
        """设置密码（哈希）"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S')
        }