# -*- coding: utf-8 -*-
"""
接码平台API封装模块
封装好助码平台的所有API接口
"""

import requests
import time
import json
from typing import Dict, Optional, Tuple
from config import (
    API_USER, API_PASS, API_SERVERS, PROJECT_ID, PROVINCE, PARAGRAPH, 
    EXCLUDE, ASCRIPTION, ISP, AUTHOR, HTTP_TIMEOUT, MAX_RETRY_COUNT, 
    RETRY_INTERVAL, MIN_BALANCE_WARNING, MIN_BALANCE_STOP
)
from logger_config import get_register_logger


class SmsApiClient:
    """接码平台API客户端"""
    
    def __init__(self):
        self.logger = get_register_logger()
        self.token = None
        self.current_server = API_SERVERS[0]  # 默认使用第一个服务器
        self.session = requests.Session()
        self.session.timeout = HTTP_TIMEOUT
    
    def _make_request(self, endpoint: str, params: Dict = None, method: str = 'GET') -> Optional[Dict]:
        """发送HTTP请求"""
        if params is None:
            params = {}
        
        url = f"{self.current_server}/sms/"
        
        for attempt in range(MAX_RETRY_COUNT):
            try:
                if method.upper() == 'GET':
                    response = self.session.get(url, params={**params, **{'api': endpoint}})
                else:
                    response = self.session.post(url, params={**params, **{'api': endpoint}})
                
                response.raise_for_status()
                result = response.json()
                
                # 检查API返回的状态码
                if result.get('code') in ['0', 0, '200', 200]:
                    return result
                else:
                    self.logger.log_error(f"API请求失败: {endpoint}", result.get('msg', '未知错误'))
                    return None
                    
            except requests.exceptions.RequestException as e:
                self.logger.log_error(f"HTTP请求异常: {endpoint} (尝试 {attempt + 1}/{MAX_RETRY_COUNT})", e)
                if attempt < MAX_RETRY_COUNT - 1:
                    time.sleep(RETRY_INTERVAL)
                else:
                    # 尝试切换服务器
                    if len(API_SERVERS) > 1:
                        current_index = API_SERVERS.index(self.current_server)
                        next_index = (current_index + 1) % len(API_SERVERS)
                        self.current_server = API_SERVERS[next_index]
                        self.logger.log_info(f"切换到服务器: {self.current_server}")
            except json.JSONDecodeError as e:
                self.logger.log_error(f"JSON解析错误: {endpoint}", e)
                return None
        
        return None
    
    def login(self) -> bool:
        """登录获取token"""
        self.logger.log_info("正在登录接码平台...")
        
        params = {
            'user': API_USER,
            'pass': API_PASS
        }
        
        result = self._make_request('login', params)
        if result and 'token' in result:
            self.token = result['token']
            self.logger.log_info("登录成功，获取到token")
            return True
        else:
            self.logger.log_error("登录失败")
            return False
    
    def get_account_info(self) -> Optional[Dict]:
        """获取账户信息"""
        if not self.token:
            self.logger.log_error("未登录，无法获取账户信息")
            return None
        
        params = {'token': self.token}
        result = self._make_request('getSummary', params)
        
        if result:
            balance = float(result.get('money', 0))
            max_numbers = result.get('num', 0)
            
            self.logger.log_info(f"账户余额: {balance}元, 最大区号数量: {max_numbers}")
            
            # 检查余额
            if balance < MIN_BALANCE_STOP:
                self.logger.log_balance_insufficient(balance)
                return None
            elif balance < MIN_BALANCE_WARNING:
                self.logger.log_balance_warning(balance)
            
            return {
                'balance': balance,
                'max_numbers': max_numbers
            }
        
        return None
    
    def get_phone_number(self) -> Optional[Dict]:
        """获取手机号"""
        if not self.token:
            self.logger.log_error("未登录，无法获取手机号")
            return None
        
        params = {
            'token': self.token,
            'sid': PROJECT_ID
        }
        
        # 添加可选参数
        if ISP:
            params['isp'] = ISP
        if PROVINCE:
            params['Province'] = PROVINCE
        if ASCRIPTION:
            params['ascription'] = ASCRIPTION
        if PARAGRAPH:
            params['paragraph'] = PARAGRAPH
        if EXCLUDE:
            params['exclude'] = EXCLUDE
        if AUTHOR:
            params['author'] = AUTHOR
        
        result = self._make_request('getPhone', params)
        
        if result and 'phone' in result:
            phone_info = {
                'phone': result['phone'],
                'location': result.get('phone_gsd', '未知'),
                'operator': result.get('sp', '未知'),
                'country_code': result.get('country_qu', '+86')
            }
            
            self.logger.log_info(f"获取手机号成功: {phone_info['phone']}, 归属地: {phone_info['location']}")
            return phone_info
        else:
            self.logger.log_error("获取手机号失败")
            return None
    
    def get_sms_code(self, phone: str) -> Optional[str]:
        """获取验证码"""
        if not self.token:
            self.logger.log_error("未登录，无法获取验证码")
            return None
        
        params = {
            'token': self.token,
            'sid': PROJECT_ID,
            'phone': phone
        }
        
        result = self._make_request('getMessage', params)
        
        if result and 'yzm' in result:
            sms_code = result['yzm']
            sms_content = result.get('sms', '')
            
            self.logger.log_get_sms_success(phone, sms_code)
            self.logger.log_info(f"短信内容: {sms_content}")
            return sms_code
        else:
            error_msg = result.get('msg', '未知错误') if result else '请求失败'
            self.logger.log_get_sms_failed(phone, error_msg)
            return None
    
    def release_phone(self, phone: str) -> bool:
        """释放手机号"""
        if not self.token:
            self.logger.log_error("未登录，无法释放手机号")
            return False
        
        params = {
            'token': self.token,
            'sid': PROJECT_ID,
            'phone': phone
        }
        
        result = self._make_request('cancelRecv', params)
        
        if result:
            self.logger.log_phone_released(phone)
            return True
        else:
            self.logger.log_error(f"释放手机号失败: {phone}")
            return False
    
    def blacklist_phone(self, phone: str) -> bool:
        """拉黑手机号"""
        if not self.token:
            self.logger.log_error("未登录，无法拉黑手机号")
            return False
        
        params = {
            'token': self.token,
            'sid': PROJECT_ID,
            'phone': phone
        }
        
        result = self._make_request('addBlacklist', params)
        
        if result:
            self.logger.log_phone_blacklisted(phone)
            return True
        else:
            self.logger.log_error(f"拉黑手机号失败: {phone}")
            return False
    
    def release_and_blacklist_phone(self, phone: str) -> bool:
        """释放并拉黑手机号"""
        success = True
        
        # 先释放
        if not self.release_phone(phone):
            success = False
        
        # 再拉黑
        if not self.blacklist_phone(phone):
            success = False
        
        return success
