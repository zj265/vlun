from contextlib import contextmanager
from models import db
import logging

logger = logging.getLogger(__name__)

@contextmanager
def db_session():
    """数据库会话上下文管理器"""
    try:
        yield db.session
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        logger.error(f"数据库操作失败: {str(e)}")
        raise
    finally:
        db.session.close()

def init_db():
    """初始化数据库（创建所有表）"""
    with db.session.begin():
        db.create_all()
    logger.info("数据库表初始化完成")