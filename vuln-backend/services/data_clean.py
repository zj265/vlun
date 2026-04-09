import pandas as pd
import numpy as np
import logging
from models.vulnerability import Vulnerability
from utils.db_utils import db_session

logger = logging.getLogger(__name__)

def clean_vulnerability_data():
    """清洗漏洞数据"""
    try:
        with db_session() as session:
            # 查询所有漏洞数据
            vulns = session.query(Vulnerability).all()
            if not vulns:
                logger.info("无漏洞数据需要清洗")
                return 0
            
            # 转换为DataFrame
            vuln_data = []
            for vuln in vulns:
                vuln_data.append({
                    'id': vuln.id,
                    'cve_id': vuln.cve_id,
                    'cnvd_id': vuln.cnvd_id,
                    'cvss_score': float(vuln.cvss_score) if vuln.cvss_score else None,
                    'publish_time': vuln.publish_time,
                    'affect_products': vuln.affect_products,
                    'description': vuln.description
                })
            
            df = pd.DataFrame(vuln_data)
            
            # 1. 去重：按CVE ID去重，保留最新的记录
            df = df.sort_values('publish_time', ascending=False).drop_duplicates(subset='cve_id', keep='first')
            
            # 2. 缺失值处理
            # 补全影响产品（从描述中提取）
            def extract_products(desc):
                if pd.isna(desc):
                    return ''
                import re
                # 简单提取产品关键词
                products = re.findall(r'(Windows \d+|Linux|MySQL|Apache|Nginx|Java \d+)', desc)
                return ','.join(list(set(products))) if products else ''
            
            df['affect_products'] = df.apply(
                lambda x: extract_products(x['description']) if pd.isna(x['affect_products']) else x['affect_products'],
                axis=1
            )
            
            # 3. 异常值过滤
            # 过滤无效CVSS评分
            df = df[(df['cvss_score'].isna()) | ((df['cvss_score'] >= 0) & (df['cvss_score'] <= 10))]
            # 过滤无效CVE ID
            df = df[df['cve_id'].str.match(r'CVE-\d{4}-\d{4,7}', na=False)]
            
            # 4. 更新数据库
            cleaned_ids = df['id'].tolist()
            # 删除未在清洗结果中的记录
            session.query(Vulnerability).filter(~Vulnerability.id.in_(cleaned_ids)).delete(synchronize_session=False)
            
            # 更新缺失值
            for _, row in df.iterrows():
                vuln = session.query(Vulnerability).get(row['id'])
                if vuln:
                    vuln.affect_products = row['affect_products']
                    vuln.cnvd_id = row['cnvd_id'] if pd.notna(row['cnvd_id']) else vuln.cnvd_id
            
            cleaned_count = len(df)
            logger.info(f"漏洞数据清洗完成，清洗后剩余 {cleaned_count} 条数据")
            return cleaned_count
    
    except Exception as e:
        logger.error(f"漏洞数据清洗失败: {str(e)}", exc_info=True)
        return 0