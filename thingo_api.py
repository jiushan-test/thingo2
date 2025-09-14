# -*- coding: utf-8 -*-
"""
Thingo注册API封装模块
封装Thingo平台的注册相关API接口
"""

import requests
import json
import time
from typing import Dict, Optional, Tuple
from config import (
    THINGO_BASE_URL, SEND_SMS_API, VERIFY_SMS_API, REGISTER_API,
    HEADERS, SEND_SMS_FLOW_ID, VERIFY_SMS_FLOW_ID, REGISTER_FLOW_ID,
    INVITE_USER_ID, HTTP_TIMEOUT, MAX_RETRY_COUNT, RETRY_INTERVAL
)
from logger_config import get_register_logger


class ThingoApiClient:
    """Thingo API客户端"""
    
    def __init__(self):
        self.logger = get_register_logger()
        self.session = requests.Session()
        self.session.timeout = HTTP_TIMEOUT
        
        # 设置默认请求头
        self.session.headers.update(HEADERS)
    
    def _make_request(self, endpoint: str, data: Dict, method: str = 'POST') -> Optional[Dict]:
        """发送HTTP请求"""
        url = f"{THINGO_BASE_URL}{endpoint}"
        
        for attempt in range(MAX_RETRY_COUNT):
            try:
                if method.upper() == 'POST':
                    response = self.session.post(url, json=data)
                else:
                    response = self.session.get(url, params=data)
                
                response.raise_for_status()
                result = response.json()
                
                # 检查API返回的状态
                if result.get('result') is True and result.get('status') == 200:
                    return result
                else:
                    error_msg = result.get('message', '未知错误')
                    self.logger.log_error(f"Thingo API请求失败: {endpoint}", error_msg)
                    return None
                    
            except requests.exceptions.RequestException as e:
                self.logger.log_error(f"HTTP请求异常: {endpoint} (尝试 {attempt + 1}/{MAX_RETRY_COUNT})", e)
                if attempt < MAX_RETRY_COUNT - 1:
                    time.sleep(RETRY_INTERVAL)
            except json.JSONDecodeError as e:
                self.logger.log_error(f"JSON解析错误: {endpoint}", e)
                return None
        
        return None
    
    def send_sms_verification(self, phone: str) -> bool:
        """发送短信验证码"""
        self.logger.log_info(f"正在向 {phone} 发送验证码...")
        
        data = {
            "flowId": SEND_SMS_FLOW_ID,
            "params": {
                "cellphoneNumber": phone
            }
        }
        
        result = self._make_request(SEND_SMS_API, data)
        
        if result:
            self.logger.log_send_sms_success(phone)
            return True
        else:
            self.logger.log_send_sms_failed(phone, "发送验证码请求失败")
            return False
    
    def verify_sms_code(self, phone: str, verification_code: str) -> bool:
        """验证短信验证码"""
        self.logger.log_info(f"正在验证 {phone} 的验证码: {verification_code}")
        
        data = {
            "flowId": VERIFY_SMS_FLOW_ID,
            "params": {
                "cellphoneNumber": phone,
                "verificationCode": verification_code
            }
        }
        
        result = self._make_request(VERIFY_SMS_API, data)
        
        if result:
            # 检查验证结果
            verification_results = result.get('data', {}).get('value', {}).get('verificationResults')
            if verification_results is True:
                self.logger.log_info(f"验证码验证成功: {phone}")
                return True
            else:
                self.logger.log_error(f"验证码验证失败: {phone}", "验证码不正确")
                return False
        else:
            self.logger.log_error(f"验证码验证请求失败: {phone}", "请求失败")
            return False
    
    def register_user(self, phone: str, password: str = "") -> Optional[Dict]:
        """注册用户"""
        self.logger.log_info(f"正在注册用户: {phone}")
        
        data = {
            "flowId": REGISTER_FLOW_ID,
            "params": {
                "registeredUser": {
                    "phone": phone,
                    "password": password,
                    "inviteUserId": INVITE_USER_ID
                },
                "loginTypeVo": 1
            }
        }
        
        result = self._make_request(REGISTER_API, data)
        
        if result:
            # 检查注册结果
            data_value = result.get('data', {}).get('value', {})
            is_registration_successful = data_value.get('isRegistrationSuccessful')
            login_results = data_value.get('loginResults')
            
            if is_registration_successful is True and login_results == "true":
                self.logger.log_info(f"用户注册成功: {phone}")
                
                # 提取用户信息
                user_info = {
                    'phone': phone,
                    'registration_successful': True,
                    'login_successful': True,
                    'apple_nickname': data_value.get('appleNickname', ''),
                    'apple_open_id': data_value.get('appleOpenId', ''),
                    'wechat_open_id': data_value.get('weChatOpenId', ''),
                    'wechat_nickname': data_value.get('weChatNickname', ''),
                    'qq_nickname': data_value.get('qQNickname', ''),
                    'qq_open_id': data_value.get('qqopenId', '')
                }
                
                return user_info
            else:
                self.logger.log_error(f"用户注册失败: {phone}", "注册或登录状态异常")
                return None
        else:
            self.logger.log_error(f"用户注册请求失败: {phone}", "请求失败")
            return None
    
    def complete_registration_flow(self, phone: str, verification_code: str, password: str = "") -> Optional[Dict]:
        """完整的注册流程：验证验证码 + 注册用户"""
        # 第一步：验证验证码
        if not self.verify_sms_code(phone, verification_code):
            return None
        
        # 第二步：注册用户
        user_info = self.register_user(phone, password)
        return user_info


class ThingoRegistrationManager:
    """Thingo注册管理器"""
    
    def __init__(self):
        self.api_client = ThingoApiClient()
        self.logger = get_register_logger()
    
    def register_with_phone_and_code(self, phone: str, verification_code: str, password: str = "") -> Tuple[bool, Optional[Dict]]:
        """使用手机号和验证码进行注册"""
        try:
            # 执行完整的注册流程
            user_info = self.api_client.complete_registration_flow(phone, verification_code, password)
            
            if user_info:
                return True, user_info
            else:
                return False, None
                
        except Exception as e:
            self.logger.log_error(f"注册过程中发生异常: {phone}", e)
            return False, None
    
    def send_verification_code(self, phone: str) -> bool:
        """发送验证码"""
        try:
            return self.api_client.send_sms_verification(phone)
        except Exception as e:
            self.logger.log_error(f"发送验证码过程中发生异常: {phone}", e)
            return False
