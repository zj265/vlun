import requests
import time
import logging
from datetime import datetime, timedelta
from models.vulnerability import Vulnerability
from utils.db_utils import db_session
from config import Config

logger = logging.getLogger(__name__)

def collect_nvd_data():
    """采集NVD漏洞数据"""
    try:
        # 时间范围：近24小时
        end_time = datetime.now()
        start_time = end_time - timedelta(days=1)
        start_str = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')
        end_str = end_time.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        params = {
            'pubStartDate': start_str,
            'pubEndDate': end_str,
            'resultsPerPage': Config.NVD_RESULTS_PER_PAGE,
            'startIndex': 0
        }
        
        total_collected = 0
        while True:
            try:
                response = requests.get(Config.NVD_API_URL, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
            except requests.exceptions.RequestException as e:
                logger.error(f"NVD API请求失败: {str(e)}")
                break
            
            # 解析数据
            vulnerabilities = data.get('vulnerabilities', [])
            if not vulnerabilities:
                break
            
            with db_session() as session:
                for item in vulnerabilities:
                    cve_data = item['cve']
                    cve_id = cve_data['id']
                    
                    # 检查是否已存在
                    existing_vuln = session.query(Vulnerability).filter_by(cve_id=cve_id).first()
                    if existing_vuln:
                        continue
                    
                    # 提取CVSS评分
                    cvss_score = None
                    cvss_version = None
                    metrics = cve_data.get('metrics', {})
                    if 'cvssMetricV31' in metrics:
                        cvss_metric = metrics['cvssMetricV31'][0]['cvssData']
                        cvss_score = cvss_metric['baseScore']
                        cvss_version = 'v3'
                    elif 'cvssMetricV2' in metrics:
                        cvss_metric = metrics['cvssMetricV2'][0]['cvssData']
                        cvss_score = cvss_metric['baseScore']
                        cvss_version = 'v2'
                    
                    # 提取影响产品
                    affect_products = []
                    for config in cve_data.get('configurations', []):
                        for match in config.get('cpeMatch', []):
                            affect_products.append(match['criteria'])
                    affect_products_str = ','.join(affect_products)[:500]
                    
                    # 提取描述
                    description = ''
                    for desc in cve_data.get('descriptions', []):
                        if desc.get('lang') == 'en':
                            description = desc.get('value', '')
                            break
                    
                    # 提取发布时间
                    publish_time = datetime.fromisoformat(cve_data['published'].replace('Z', '+00:00'))
                    
                    # 创建漏洞记录
                    vuln = Vulnerability(
                        cve_id=cve_id,
                        name=description[:200],
                        cvss_score=cvss_score,
                        cvss_version=cvss_version,
                        affect_products=affect_products_str,
                        description=description,
                        publish_time=publish_time
                    )
                    session.add(vuln)
                    total_collected += 1
            
            # 分页处理
            total_results = data.get('totalResults', 0)
            params['startIndex'] += Config.NVD_RESULTS_PER_PAGE
            if params['startIndex'] >= total_results:
                break
            
            # 避免限流
            time.sleep(Config.NVD_REQUEST_INTERVAL)
        
        logger.info(f"NVD数据采集完成，新增漏洞 {total_collected} 条，时间范围: {start_str} 至 {end_str}")
        return total_collected
    
    except Exception as e:
        logger.error(f"NVD数据采集异常: {str(e)}", exc_info=True)
        return 0

def collect_cnvd_data():
    """采集CNVD漏洞数据（示例）"""
    # 需根据CNVD官方API文档实现
    logger.info("CNVD数据采集功能待实现")
    return 0

def check_subscription_match(vuln):
    """检查漏洞是否匹配订阅规则，触发通知"""
    from models.subscription import Subscription
    from services.notify_service import send_vuln_notification
    
    with db_session() as session:
        # 查询所有启用的订阅规则
        subs = session.query(Subscription).filter_by(status=True).all()
        
        for sub in subs:
            # 检查CVSS评分
            if vuln.cvss_score is None:
                continue
            if not (sub.min_cvss_score <= vuln.cvss_score <= sub.max_cvss_score):
                continue
            
            # 检查影响资产
            if sub.affect_asset_ids:
                asset_ids = [id.strip() for id in sub.affect_asset_ids.split(',')]
                # 简化匹配：检查漏洞影响产品是否包含资产相关信息
                # 实际场景需更精准的资产-漏洞匹配逻辑
                asset_match = False
                from models.asset import Asset
                for asset_id in asset_ids:
                    asset = session.query(Asset).get(int(asset_id))
                    if asset and asset.asset_name in vuln.affect_products:
                        asset_match = True
                        break
                if not asset_match:
                    continue
            
            # 触发通知
            send_vuln_notification(sub.user_id, vuln, sub)
    
    return True