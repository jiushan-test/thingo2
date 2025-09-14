# -*- coding: utf-8 -*-
"""
日志配置模块
提供统一的日志记录功能
"""

import os
import logging
import logging.handlers
from datetime import datetime
from config import LOG_DIR, LOG_FILE_FORMAT, LOG_LEVEL, CONSOLE_LOG_LEVEL, LOG_FORMAT, DATE_FORMAT


class LoggerManager:
    """日志管理器"""
    
    def __init__(self):
        self.logger = None
        self.setup_logger()
    
    def setup_logger(self):
        """设置日志记录器"""
        # 创建日志目录
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR)
        
        # 创建logger
        self.logger = logging.getLogger('thingo_register')
        self.logger.setLevel(getattr(logging, LOG_LEVEL))
        
        # 清除已有的处理器
        self.logger.handlers.clear()
        
        # 创建格式化器
        formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
        
        # 创建文件处理器（按日期轮转）
        log_filename = datetime.now().strftime(LOG_FILE_FORMAT)
        log_filepath = os.path.join(LOG_DIR, log_filename)
        
        file_handler = logging.handlers.TimedRotatingFileHandler(
            log_filepath,
            when='midnight',
            interval=1,
            backupCount=30,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, LOG_LEVEL))
        file_handler.setFormatter(formatter)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, CONSOLE_LOG_LEVEL))
        console_handler.setFormatter(formatter)
        
        # 添加处理器到logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def get_logger(self):
        """获取日志记录器"""
        return self.logger


class RegisterLogger:
    """注册日志记录器"""
    
    def __init__(self):
        self.logger_manager = LoggerManager()
        self.logger = self.logger_manager.get_logger()
    
    def log_start_register(self, phone, phone_location):
        """记录开始注册"""
        self.logger.info(f"开始注册 - 手机号: {phone}, 归属地: {phone_location}")
    
    def log_send_sms_success(self, phone):
        """记录发送验证码成功"""
        self.logger.info(f"发送验证码成功 - 手机号: {phone}")
    
    def log_send_sms_failed(self, phone, error):
        """记录发送验证码失败"""
        self.logger.error(f"发送验证码失败 - 手机号: {phone}, 错误: {error}")
    
    def log_get_sms_success(self, phone, sms_code):
        """记录获取验证码成功"""
        self.logger.info(f"获取验证码成功 - 手机号: {phone}, 验证码: {sms_code}")
    
    def log_get_sms_failed(self, phone, error):
        """记录获取验证码失败"""
        self.logger.error(f"获取验证码失败 - 手机号: {phone}, 错误: {error}")
    
    def log_register_success(self, phone, phone_location):
        """记录注册成功"""
        self.logger.info(f"注册成功 - 手机号: {phone}, 归属地: {phone_location}")
    
    def log_register_failed(self, phone, phone_location, error):
        """记录注册失败"""
        self.logger.error(f"注册失败 - 手机号: {phone}, 归属地: {phone_location}, 错误: {error}")
    
    def log_phone_released(self, phone):
        """记录号码释放"""
        self.logger.info(f"号码已释放 - 手机号: {phone}")
    
    def log_phone_blacklisted(self, phone):
        """记录号码拉黑"""
        self.logger.info(f"号码已拉黑 - 手机号: {phone}")
    
    def log_balance_warning(self, balance):
        """记录余额警告"""
        self.logger.warning(f"余额不足警告 - 当前余额: {balance}元")
    
    def log_balance_insufficient(self, balance):
        """记录余额不足"""
        self.logger.error(f"余额不足，停止运行 - 当前余额: {balance}元")
    
    def log_task_completed(self, success_count, total_count):
        """记录任务完成"""
        self.logger.info(f"任务完成 - 成功注册: {success_count}, 总尝试: {total_count}")
    
    def log_night_skip(self):
        """记录夜晚跳过"""
        self.logger.info("当前为夜晚时段，跳过注册")
    
    def log_error(self, message, error=None):
        """记录错误"""
        if error:
            self.logger.error(f"{message} - 错误详情: {str(error)}")
        else:
            self.logger.error(message)
    
    def log_info(self, message):
        """记录信息"""
        self.logger.info(message)
    
    def log_warning(self, message):
        """记录警告"""
        self.logger.warning(message)


# 全局日志记录器实例
register_logger = RegisterLogger()


def get_register_logger():
    """获取注册日志记录器"""
    return register_logger
