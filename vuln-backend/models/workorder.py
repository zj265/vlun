from datetime import datetime
from models import db

class WorkOrder(db.Model):
    __tablename__ = 'workorder'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_no = db.Column(db.String(50), unique=True, nullable=False, index=True)
    vuln_id = db.Column(db.Integer, db.ForeignKey('vulnerability.id'), nullable=False)
    asset_id = db.Column(db.Integer, db.ForeignKey('asset.id'), nullable=False)
    assign_to = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='pending', index=True)  # pending/processing/fixed/closed
    priority = db.Column(db.String(20), default='medium')  # high/medium/low
    description = db.Column(db.Text, nullable=True)
    repair_result = db.Column(db.Text, nullable=True)
    create_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    def generate_order_no(self):
        """生成工单编号 WO-20250520-0001"""
        prefix = 'WO'
        date_str = datetime.now().strftime('%Y%m%d')
        # 获取当日最大编号
        max_order = WorkOrder.query.filter(
            WorkOrder.order_no.like(f'{prefix}-{date_str}-%')
        ).order_by(WorkOrder.order_no.desc()).first()
        
        if max_order:
            num = int(max_order.order_no.split('-')[2]) + 1
        else:
            num = 1
        
        return f'{prefix}-{date_str}-{num:04d}'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'order_no': self.order_no,
            'vuln_id': self.vuln_id,
            'vuln_name': self.vulnerability.name if self.vulnerability else '',
            'asset_id': self.asset_id,
            'asset_name': self.asset.asset_name if self.asset else '',
            'assign_to': self.assign_to,
            'assign_name': self.assignee.username if self.assignee else '',
            'status': self.status,
            'priority': self.priority,
            'description': self.description,
            'repair_result': self.repair_result,
            'create_user_id': self.create_user_id,
            'create_user_name': self.creator.username if self.creator else '',
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'update_time': self.update_time.strftime('%Y-%m-%d %H:%M:%S')
        }