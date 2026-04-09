from datetime import datetime
from models import db

class Subscription(db.Model):
    __tablename__ = 'subscription'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    sub_name = db.Column(db.String(100), nullable=False)
    vuln_type = db.Column(db.String(50), nullable=True)
    min_cvss_score = db.Column(db.Numeric(3, 1), default=0.0)
    max_cvss_score = db.Column(db.Numeric(3, 1), default=10.0)
    affect_asset_ids = db.Column(db.String(200), nullable=True)  # 逗号分隔的资产ID
    notify_way = db.Column(db.String(20), nullable=False, default='email')  # email/system
    notify_frequency = db.Column(db.String(20), default='real_time')  # real_time/daily
    status = db.Column(db.Boolean, default=True)  # True-启用，False-禁用
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'sub_name': self.sub_name,
            'vuln_type': self.vuln_type,
            'min_cvss_score': float(self.min_cvss_score) if self.min_cvss_score else 0.0,
            'max_cvss_score': float(self.max_cvss_score) if self.max_cvss_score else 10.0,
            'affect_asset_ids': self.affect_asset_ids,
            'notify_way': self.notify_way,
            'notify_frequency': self.notify_frequency,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S')
        }