import os
from dotenv import load_dotenv

# 加载环境变量（确保项目根目录有 .env 文件）
load_dotenv()

class Config:
    # ========== 1. SQLite数据库配置（优先用SQLite，避免SQL Server配置复杂） ==========
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    # 确保数据库文件生成在项目根目录，路径无特殊字符
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'vuln.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # 关闭不必要的警告
    SQLALCHEMY_ECHO = False  # 生产环境关闭，开发时可设为True查看SQL语句
    
    # ========== 2. 核心认证配置（避免重复定义） ==========
    SECRET_KEY = os.getenv('SECRET_KEY', 'vuln-db-2025')  # 唯一定义
    # JWT配置
    JWT_SECRET_KEY = SECRET_KEY
    JWT_EXPIRE_HOURS = int(os.getenv('JWT_EXPIRE_HOURS', 24))  # 唯一定义
    
    # ========== 3. 定时任务配置 ==========
    SCHEDULER_API_ENABLED = True
    SCHEDULER_TIMEZONE = 'Asia/Shanghai'
    
    # ========== 4. NVD/CNVD API配置 ==========
    NVD_API_URL = 'https://services.nvd.nist.gov/rest/json/cves/2.0'
    NVD_REQUEST_INTERVAL = 6  # 秒，避免限流
    NVD_RESULTS_PER_PAGE = 100
    CNVD_API_URL = 'https://www.cnvd.org.cn/api/v3/vulnerabilities'
    CNVD_API_KEY = os.getenv('CNVD_API_KEY', '')
    
    # ========== 5. 邮件配置（简化，优先保证核心功能） ==========
    SMTP_CONFIG = {
        'server': os.getenv('SMTP_SERVER', 'smtp.qq.com'),
        'port': int(os.getenv('SMTP_PORT', 587)),
        'user': os.getenv('SMTP_USER', '2216651846@qq.com'),
        'pass': os.getenv('SMTP_PASS', 'your_email_auth_code')  # 后续替换为真实授权码
    }
    
    # ========== 6. 日志配置 ==========
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/vuln_platform.log'
    # 确保日志目录存在
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)