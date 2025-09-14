# -*- coding: utf-8 -*-
"""
接码平台管理器
支持多平台自动切换功能
"""

import time
from typing import Dict, Optional
from sms_api import SmsApiClient
from yeziapi_client import YeziApiClient
from logger_config import get_register_logger
from config import (
    DEFAULT_SMS_PLATFORM, ENABLE_PLATFORM_SWITCHING,
    MAX_SERVER_FAILURES, MAX_PLATFORM_FAILURES, 
    FAILURE_RESET_TIME, PLATFORM_SWITCH_COOLDOWN
)


class PlatformFailureTracker:
    """平台失败追踪器"""
    
    def __init__(self):
        self.server_failures = {}  # 服务器失败计数
        self.platform_failures = {}  # 平台失败计数
        self.last_failure_time = {}  # 最后失败时间
        self.last_switch_time = {}  # 最后切换时间
    
    def record_server_failure(self, platform: str, server: str):
        """记录服务器失败"""
        key = f"{platform}_{server}"
        current_time = time.time()
        
        # 重置过期的失败计数
        if key in self.last_failure_time:
            if current_time - self.last_failure_time[key] > FAILURE_RESET_TIME:
                self.server_failures[key] = 0
        
        self.server_failures[key] = self.server_failures.get(key, 0) + 1
        self.last_failure_time[key] = current_time
    
    def record_platform_failure(self, platform: str):
        """记录平台失败"""
        current_time = time.time()
        
        # 重置过期的失败计数
        if platform in self.last_failure_time:
            if current_time - self.last_failure_time[platform] > FAILURE_RESET_TIME:
                self.platform_failures[platform] = 0
        
        self.platform_failures[platform] = self.platform_failures.get(platform, 0) + 1
        self.last_failure_time[platform] = current_time
    
    def should_switch_server(self, platform: str, server: str) -> bool:
        """判断是否应该切换服务器"""
        key = f"{platform}_{server}"
        return self.server_failures.get(key, 0) >= MAX_SERVER_FAILURES
    
    def should_switch_platform(self, platform: str) -> bool:
        """判断是否应该切换平台"""
        if not ENABLE_PLATFORM_SWITCHING:
            return False
        
        # 检查冷却时间
        if platform in self.last_switch_time:
            if time.time() - self.last_switch_time[platform] < PLATFORM_SWITCH_COOLDOWN:
                return False
        
        return self.platform_failures.get(platform, 0) >= MAX_PLATFORM_FAILURES
    
    def record_switch(self, platform: str):
        """记录平台切换"""
        self.last_switch_time[platform] = time.time()
        # 重置失败计数
        self.platform_failures[platform] = 0
    
    def reset_failures(self, platform: str):
        """重置平台失败计数"""
        self.platform_failures[platform] = 0
        # 重置相关服务器失败计数
        keys_to_reset = [key for key in self.server_failures.keys() if key.startswith(f"{platform}_")]
        for key in keys_to_reset:
            self.server_failures[key] = 0


class MultiPlatformSmsClient:
    """多平台接码客户端"""
    
    def __init__(self):
        self.logger = get_register_logger()
        self.failure_tracker = PlatformFailureTracker()
        
        # 初始化平台客户端
        self.platforms = {
            'haozhuma': SmsApiClient(),
            'yezi': YeziApiClient()
        }
        
        # 当前使用的平台
        self.current_platform = DEFAULT_SMS_PLATFORM
        self.current_client = self.platforms[self.current_platform]
        
        self.logger.log_info(f"多平台接码客户端初始化完成，当前平台: {self.current_platform}")
    
    def _switch_platform(self, target_platform: str = None) -> bool:
        """切换到指定平台或自动选择备用平台"""
        if not ENABLE_PLATFORM_SWITCHING and target_platform is None:
            self.logger.log_warning("平台自动切换已禁用")
            return False

        old_platform = self.current_platform

        if target_platform:
            # 手动指定目标平台
            if target_platform not in self.platforms:
                self.logger.log_error(f"指定的平台不存在: {target_platform}")
                return False
            if target_platform == self.current_platform:
                self.logger.log_info(f"已经在使用 {target_platform} 平台")
                return True
            new_platform = target_platform
        else:
            # 自动选择备用平台
            available_platforms = [p for p in self.platforms.keys() if p != self.current_platform]
            if not available_platforms:
                self.logger.log_error("没有可用的备用平台")
                return False
            new_platform = available_platforms[0]  # 选择第一个可用平台

        self.logger.log_info(f"正在从 {old_platform} 切换到 {new_platform} 平台")

        # 记录切换
        self.failure_tracker.record_switch(old_platform)

        # 切换平台
        self.current_platform = new_platform
        self.current_client = self.platforms[new_platform]

        self.logger.log_info(f"平台切换完成: {old_platform} -> {new_platform}")
        return True

    def manual_switch_platform(self, target_platform: str) -> bool:
        """手动切换到指定平台"""
        return self._switch_platform(target_platform)
    
    def _handle_failure(self, operation: str, error: Exception = None) -> bool:
        """处理操作失败"""
        # 记录平台失败
        self.failure_tracker.record_platform_failure(self.current_platform)

        # 记录错误信息
        if error:
            self.logger.log_error(f"操作 {operation} 失败", error)
        
        # 记录服务器失败（如果客户端支持）
        if hasattr(self.current_client, 'current_server'):
            server = self.current_client.current_server
            self.failure_tracker.record_server_failure(self.current_platform, server)
        
        # 检查是否需要切换平台
        if self.failure_tracker.should_switch_platform(self.current_platform):
            self.logger.log_warning(f"{self.current_platform} 平台失败次数过多，尝试切换平台")
            return self._switch_platform()
        
        return False
    
    def login(self) -> bool:
        """登录当前平台"""
        try:
            success = self.current_client.login()
            if success:
                # 重置失败计数
                self.failure_tracker.reset_failures(self.current_platform)
                return True
            else:
                # 处理失败
                if self._handle_failure('login'):
                    # 切换平台后重试
                    return self.current_client.login()
                return False
        except Exception as e:
            self.logger.log_error(f"{self.current_platform} 平台登录异常", e)
            if self._handle_failure('login', e):
                try:
                    return self.current_client.login()
                except:
                    return False
            return False
    
    def get_account_info(self) -> Optional[Dict]:
        """获取账户信息"""
        try:
            result = self.current_client.get_account_info()
            if result:
                # 重置失败计数
                self.failure_tracker.reset_failures(self.current_platform)
                return result
            else:
                # 处理失败
                if self._handle_failure('get_account_info'):
                    # 切换平台后重试
                    return self.current_client.get_account_info()
                return None
        except Exception as e:
            self.logger.log_error(f"{self.current_platform} 平台获取账户信息异常", e)
            if self._handle_failure('get_account_info', e):
                try:
                    return self.current_client.get_account_info()
                except:
                    return None
            return None
    
    def get_phone_number(self) -> Optional[Dict]:
        """获取手机号"""
        try:
            result = self.current_client.get_phone_number()
            if result:
                # 重置失败计数
                self.failure_tracker.reset_failures(self.current_platform)
                # 添加平台信息
                result['platform'] = self.current_platform
                return result
            else:
                # 处理失败
                if self._handle_failure('get_phone_number'):
                    # 切换平台后重试
                    result = self.current_client.get_phone_number()
                    if result:
                        result['platform'] = self.current_platform
                    return result
                return None
        except Exception as e:
            error_msg = str(e)
            self.logger.log_error(f"{self.current_platform} 平台获取手机号异常", e)

            # 椰子云取卡数限制的特殊处理
            if "椰子云取卡数限制" in error_msg and self.current_platform == "yezi":
                self.logger.log_warning("椰子云取卡数限制，立即切换到备用平台")
                if self._switch_platform():
                    try:
                        result = self.current_client.get_phone_number()
                        if result:
                            result['platform'] = self.current_platform
                        return result
                    except:
                        return None
                return None

            # 普通异常处理
            if self._handle_failure('get_phone_number', e):
                try:
                    result = self.current_client.get_phone_number()
                    if result:
                        result['platform'] = self.current_platform
                    return result
                except:
                    return None
            return None
    
    def get_sms_code(self, phone: str) -> Optional[str]:
        """获取验证码"""
        try:
            result = self.current_client.get_sms_code(phone)
            if result:
                # 重置失败计数
                self.failure_tracker.reset_failures(self.current_platform)
            return result
        except Exception as e:
            self.logger.log_error(f"{self.current_platform} 平台获取验证码异常", e)
            return None
    
    def release_phone(self, phone: str) -> bool:
        """释放手机号"""
        try:
            return self.current_client.release_phone(phone)
        except Exception as e:
            self.logger.log_error(f"{self.current_platform} 平台释放手机号异常", e)
            return False
    
    def blacklist_phone(self, phone: str) -> bool:
        """拉黑手机号"""
        try:
            return self.current_client.blacklist_phone(phone)
        except Exception as e:
            self.logger.log_error(f"{self.current_platform} 平台拉黑手机号异常", e)
            return False
    
    def release_and_blacklist_phone(self, phone: str) -> bool:
        """释放并拉黑手机号"""
        try:
            return self.current_client.release_and_blacklist_phone(phone)
        except Exception as e:
            self.logger.log_error(f"{self.current_platform} 平台释放拉黑手机号异常", e)
            return False
    
    def get_current_platform(self) -> str:
        """获取当前使用的平台"""
        return self.current_platform
    
    def get_platform_status(self) -> Dict:
        """获取平台状态信息"""
        return {
            'current_platform': self.current_platform,
            'platform_failures': dict(self.failure_tracker.platform_failures),
            'server_failures': dict(self.failure_tracker.server_failures),
            'switching_enabled': ENABLE_PLATFORM_SWITCHING,
            'available_platforms': list(self.platforms.keys())
        }
