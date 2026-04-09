import pandas as pd
from io import BytesIO
import logging
from models.vulnerability import Vulnerability
from models.workorder import WorkOrder
from models.asset import Asset
from utils.db_utils import db_session

logger = logging.getLogger(__name__)

def generate_vuln_excel(params):
    """生成漏洞报表Excel"""
    try:
        with db_session() as session:
            # 构建查询
            query = session.query(Vulnerability)
            
            # 应用筛选条件
            if params.get('cve_id'):
                query = query.filter(Vulnerability.cve_id.like(f"%{params['cve_id']}%"))
            if params.get('cvss_min'):
                query = query.filter(Vulnerability.cvss_score >= params['cvss_min'])
            
            vulns = query.all()
            if not vulns:
                raise Exception("无符合条件的漏洞数据")
            
            # 转换为DataFrame
            data = []
            for vuln in vulns:
                # 统计关联工单数量
                wo_count = session.query(WorkOrder).filter_by(vuln_id=vuln.id).count()
                data.append({
                    'CVE编号': vuln.cve_id,
                    'CNVD编号': vuln.cnvd_id or '',
                    '漏洞名称': vuln.name,
                    'CVSS评分': vuln.cvss_score or '',
                    'CVSS版本': vuln.cvss_version or '',
                    '发布时间': vuln.publish_time.strftime('%Y-%m-%d') if vuln.publish_time else '',
                    '影响产品': vuln.affect_products or '',
                    '关联工单数量': wo_count
                })
            
            df = pd.DataFrame(data)
            
            # 写入Excel
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='漏洞列表', index=False)
            
            # 重置指针
            output.seek(0)
            logger.info(f"生成漏洞报表，共 {len(df)} 条数据")
            return output
        
    except Exception as e:
        logger.error(f"生成漏洞报表失败: {str(e)}", exc_info=True)
        raise

def generate_workorder_excel(params):
    """生成工单报表Excel"""
    try:
        with db_session() as session:
            # 构建查询
            query = session.query(WorkOrder)
            
            # 应用筛选条件
            if params.get('status'):
                query = query.filter(WorkOrder.status == params['status'])
            if params.get('asset_id'):
                query = query.filter(WorkOrder.asset_id == params['asset_id'])
            
            workorders = query.all()
            if not workorders:
                raise Exception("无符合条件的工单数据")
            
            # 转换为DataFrame
            data = []
            for wo in workorders:
                asset = session.query(Asset).get(wo.asset_id) if wo.asset_id else None
                vuln = session.query(Vulnerability).get(wo.vuln_id) if wo.vuln_id else None
                
                data.append({
                    '工单编号': wo.order_no,
                    '关联漏洞': vuln.cve_id if vuln else '',
                    '关联资产': asset.asset_name if asset else '',
                    '状态': wo.status,
                    '优先级': wo.priority,
                    '创建时间': wo.create_time.strftime('%Y-%m-%d') if wo.create_time else '',
                    '被分配人': wo.assignee.username if wo.assignee else '',
                    '修复结果': wo.repair_result or ''
                })
            
            df = pd.DataFrame(data)
            
            # 写入Excel
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='工单列表', index=False)
            
            # 重置指针
            output.seek(0)
            logger.info(f"生成工单报表，共 {len(df)} 条数据")
            return output
        
    except Exception as e:
        logger.error(f"生成工单报表失败: {str(e)}", exc_info=True)
        raise