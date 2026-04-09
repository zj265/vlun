from datetime import datetime
from models import db

class Asset(db.Model):
    __tablename__ = 'asset'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    asset_name = db.Column(db.String(100), nullable=False)
    asset_type = db.Column(db.String(50), nullable=False, index=True)
    version = db.Column(db.String(50), nullable=True)
    deploy_location = db.Column(db.String(100), nullable=True)
    ip_address = db.Column(db.String(200), nullable=True)
    status = db.Column(db.Boolean, default=True)  # True-在用，False-停用
    create_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关联关系
    creator = db.relationship('User', backref='assets', lazy=True)
    workorders = db.relationship('WorkOrder', backref='asset', lazy=True)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'asset_name': self.asset_name,
            'asset_type': self.asset_type,
            'version': self.version,
            'deploy_location': self.deploy_location,
            'ip_address': self.ip_address,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S')
        }