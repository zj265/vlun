import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from config import Config
from models.user import User
from utils.db_utils import db_session

logger = logging.getLogger(__name__)

def send_email(to_email, subject, content):
    """发送邮件通知"""
    try:
        # 配置邮件
        msg = MIMEMultipart()
        msg['From'] = Config.SMTP_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # 添加正文
        msg.attach(MIMEText(content, 'html', 'utf-8'))
        
        # 发送邮件
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
            server.starttls()
            server.login(Config.SMTP_USER, Config.SMTP_PASS)
            server.send_message(msg)
        
        logger.info(f"邮件已发送至 {to_email}，主题: {subject}")
        return True
    
    except Exception as e:
        logger.error(f"发送邮件失败: {str(e)}", exc_info=True)
        return False

def send_vuln_notification(user_id, vuln, sub):
    """发送漏洞通知"""
    with db_session() as session:
        user = session.query(User).get(user_id)
        if not user or not user.email:
            logger.warning(f"用户 {user_id} 无邮箱地址，无法发送通知")
            return False
        
        # 构建通知内容
        subject = f"【漏洞预警】{vuln.cve_id} - {vuln.name[:50]}"
        content = f"""
        <html>
        <body>
            <h3>漏洞预警通知</h3>
            <p>订阅规则：{sub.sub_name}</p>
            <p>CVE编号：{vuln.cve_id}</p>
            <p>漏洞名称：{vuln.name}</p>
            <p>CVSS评分：{vuln.cvss_score}</p>
            <p>发布时间：{vuln.publish_time.strftime('%Y-%m-%d %H:%M:%S') if vuln.publish_time else '未知'}</p>
            <p>影响产品：{vuln.affect_products}</p>
            <p>修复方案：{vuln.repair_solution if vuln.repair_solution else '暂无'}</p>
        </body>
        </html>
        """
        
        # 根据订阅方式发送通知
        if sub.notify_way == 'email':
            return send_email(user.email, subject, content)
        elif sub.notify_way == 'system':
            # 系统消息功能待实现
            logger.info(f"系统消息通知用户 {user_id} 关于漏洞 {vuln.cve_id} 的预警")
            return True
        
        return False

def send_workorder_notification(workorder):
    """发送工单通知"""
    with db_session() as session:
        # 通知被分配人
        if workorder.assign_to:
            user = session.query(User).get(workorder.assign_to)
            if user and user.email:
                subject = f"【工单通知】新工单已分配 - {workorder.order_no}"
                content = f"""
                <html>
                <body>
                    <h3>工单分配通知</h3>
                    <p>工单编号：{workorder.order_no}</p>
                    <p>关联漏洞：{workorder.vulnerability.cve_id if workorder.vulnerability else '未知'}</p>
                    <p>关联资产：{workorder.asset.asset_name if workorder.asset else '未知'}</p>
                    <p>优先级：{workorder.priority}</p>
                    <p>状态：{workorder.status}</p>
                    <p>描述：{workorder.description if workorder.description else '无'}</p>
                </body>
                </html>
                """
                send_email(user.email, subject, content)
        
        # 通知创建人
        creator = session.query(User).get(workorder.create_user_id)
        if creator and creator.email:
            subject = f"【工单通知】工单 {workorder.order_no} 状态更新为 {workorder.status}"
            content = f"""
            <html>
            <body>
                <h3>工单状态更新通知</h3>
                <p>工单编号：{workorder.order_no}</p>
                <p>当前状态：{workorder.status}</p>
                <p>修复结果：{workorder.repair_result if workorder.repair_result else '无'}</p>
            </body>
            </html>
            """
            send_email(creator.email, subject, content)
    
    return True