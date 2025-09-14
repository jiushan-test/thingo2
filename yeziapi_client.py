# -*- coding: utf-8 -*-
"""
椰子云接码平台API客户端
封装椰子云平台的所有API接口
"""

import requests
import time
import json
from typing import Dict, Optional, Tuple
from yeziapi_config import (
    YEZI_API_USER, YEZI_API_PASS, YEZI_API_SERVERS, YEZI_PROJECT_ID,
    YEZI_OPERATOR, YEZI_SCOPE, YEZI_SCOPE_BLACK, YEZI_ADDRESS, YEZI_LOOP,
    YEZI_SPECIAL, YEZI_PHONE_NUM, YEZI_CREATE_TIME, YEZI_API_ID,
    YEZI_HTTP_TIMEOUT, YEZI_MAX_RETRY_COUNT, YEZI_RETRY_INTERVAL,
    YEZI_MIN_BALANCE_WARNING, YEZI_MIN_BALANCE_STOP, YEZI_MIN_REMAINING_COUNT,
    YEZI_MIN_RELEASE_WAIT
)
from logger_config import get_register_logger


class YeziApiClient:
    """椰子云接码平台API客户端"""
    
    def __init__(self):
        self.logger = get_register_logger()
        self.token = None
        self.current_server = YEZI_API_SERVERS[0]  # 默认使用第一个服务器
        self.session = requests.Session()
        self.session.timeout = YEZI_HTTP_TIMEOUT
        self.server_index = 0
    
    def _make_request(self, endpoint: str, params: Dict = None, method: str = 'GET') -> Optional[Dict]:
        """发送HTTP请求"""
        if params is None:
            params = {}
        
        url = f"{self.current_server}/api/{endpoint}"
        
        for attempt in range(YEZI_MAX_RETRY_COUNT):
            try:
                if method.upper() == 'GET':
                    response = self.session.get(url, params=params)
                else:
                    response = self.session.post(url, params=params)
                
                response.raise_for_status()
                result = response.json()
                
                # 检查API返回的状态
                # 登录接口特殊处理：返回token表示成功
                if endpoint == 'logins':
                    if 'token' in result:
                        return result
                    else:
                        error_msg = result.get('message', '登录失败')
                        self.logger.log_error(f"椰子云API请求失败: {endpoint}", error_msg)
                        return None
                # 其他接口检查message字段
                elif result.get('message') == 'ok':
                    return result
                else:
                    error_msg = result.get('message', '未知错误')
                    self.logger.log_error(f"椰子云API请求失败: {endpoint}", error_msg)
                    return None
                    
            except requests.exceptions.RequestException as e:
                self.logger.log_error(f"椰子云HTTP请求异常: {endpoint} (尝试 {attempt + 1}/{YEZI_MAX_RETRY_COUNT})", e)
                if attempt < YEZI_MAX_RETRY_COUNT - 1:
                    time.sleep(YEZI_RETRY_INTERVAL)
                else:
                    # 尝试切换服务器
                    if len(YEZI_API_SERVERS) > 1:
                        self.server_index = (self.server_index + 1) % len(YEZI_API_SERVERS)
                        self.current_server = YEZI_API_SERVERS[self.server_index]
                        self.logger.log_info(f"椰子云切换到服务器: {self.current_server}")
            except json.JSONDecodeError as e:
                self.logger.log_error(f"椰子云JSON解析错误: {endpoint}", e)
                return None
        
        return None
    
    def login(self) -> bool:
        """登录获取token"""
        self.logger.log_info("正在登录椰子云接码平台...")
        
        params = {
            'username': YEZI_API_USER,
            'password': YEZI_API_PASS
        }
        
        result = self._make_request('logins', params)
        if result and 'token' in result:
            self.token = result['token']
            self.logger.log_info("椰子云登录成功，获取到token")
            
            # 记录账户信息
            if 'data' in result and result['data']:
                data = result['data'][0]
                balance = data.get('money', '0')
                user_id = data.get('id', '未知')
                user_type = data.get('leixing', '未知')
                self.logger.log_info(f"椰子云账户信息 - 余额: {balance}元, ID: {user_id}, 类型: {user_type}")
            
            return True
        else:
            self.logger.log_error("椰子云登录失败")
            return False
    
    def get_account_info(self) -> Optional[Dict]:
        """获取账户信息"""
        if not self.token:
            self.logger.log_error("椰子云未登录，无法获取账户信息")
            return None
        
        params = {'token': self.token}
        result = self._make_request('get_myinfo', params)
        
        if result and 'data' in result and result['data']:
            data = result['data'][0]
            balance = float(data.get('money', 0))
            
            self.logger.log_info(f"椰子云账户余额: {balance}元")
            
            # 检查余额
            if balance < YEZI_MIN_BALANCE_STOP:
                self.logger.log_balance_insufficient(balance)
                return None
            elif balance < YEZI_MIN_BALANCE_WARNING:
                self.logger.log_balance_warning(balance)
            
            return {
                'balance': balance,
                'max_numbers': 999999  # 椰子云没有明确的最大号码数限制
            }
        
        return None
    
    def get_phone_number(self) -> Optional[Dict]:
        """获取手机号"""
        if not self.token:
            self.logger.log_error("椰子云未登录，无法获取手机号")
            return None
        
        params = {
            'token': self.token,
            'project_id': YEZI_PROJECT_ID
        }
        
        # 添加可选参数
        if YEZI_OPERATOR:
            params['operator'] = YEZI_OPERATOR
        if YEZI_SCOPE:
            params['scope'] = YEZI_SCOPE
        if YEZI_SCOPE_BLACK:
            params['scope_black'] = YEZI_SCOPE_BLACK
        if YEZI_ADDRESS:
            params['address'] = YEZI_ADDRESS
        if YEZI_LOOP:
            params['loop'] = YEZI_LOOP
        if YEZI_SPECIAL:
            params['special'] = YEZI_SPECIAL
        if YEZI_PHONE_NUM:
            params['phone_num'] = YEZI_PHONE_NUM
        if YEZI_CREATE_TIME:
            params['creat_time'] = YEZI_CREATE_TIME
        if YEZI_API_ID:
            params['api_id'] = YEZI_API_ID
        
        result = self._make_request('get_mobile', params)
        
        if result and 'mobile' in result:
            phone = result['mobile']
            # 椰子云API返回的字段名末尾有冒号
            remaining_count = int(result.get('1分钟内剩余取卡数:', 0))
            
            # 检查剩余取卡数
            if remaining_count < YEZI_MIN_REMAINING_COUNT:
                self.logger.log_error(f"椰子云剩余取卡数过低: {remaining_count}，停止请求避免IP被拉黑")
                # 抛出特殊异常，触发平台切换
                raise Exception(f"椰子云取卡数限制: 剩余{remaining_count}次，需要切换平台")
            
            phone_info = {
                'phone': phone,
                'location': '未知',  # 椰子云API没有直接返回归属地信息
                'operator': '未知',
                'country_code': '+86',
                'remaining_count': remaining_count
            }
            
            self.logger.log_info(f"椰子云获取手机号成功: {phone}, 剩余取卡数: {remaining_count}")
            return phone_info
        else:
            self.logger.log_error("椰子云获取手机号失败")
            return None
    
    def get_sms_code(self, phone: str) -> Optional[str]:
        """获取验证码"""
        if not self.token:
            self.logger.log_error("椰子云未登录，无法获取验证码")
            return None
        
        params = {
            'token': self.token,
            'project_id': YEZI_PROJECT_ID,
            'phone_num': phone
        }
        
        # 如果使用专属取卡，需要添加special参数
        if YEZI_SPECIAL:
            params['special'] = YEZI_SPECIAL
        
        result = self._make_request('get_message', params)
        
        if result:
            if 'code' in result and result['code']:
                sms_code = result['code']
                sms_content = ''
                
                # 获取完整短信内容
                if 'data' in result and result['data']:
                    data = result['data'][0]
                    sms_content = data.get('modle', '')
                
                self.logger.log_get_sms_success(phone, sms_code)
                if sms_content:
                    self.logger.log_info(f"椰子云短信内容: {sms_content}")
                return sms_code
            else:
                # 短信还没到达
                return None
        else:
            self.logger.log_get_sms_failed(phone, "椰子云获取验证码失败")
            return None
    
    def release_phone(self, phone: str) -> bool:
        """释放手机号"""
        if not self.token:
            self.logger.log_error("椰子云未登录，无法释放手机号")
            return False
        
        params = {
            'token': self.token,
            'phone_num': phone
        }
        
        # 如果使用专属取卡，需要添加相关参数
        if YEZI_SPECIAL:
            params['special'] = YEZI_SPECIAL
            params['project_id'] = YEZI_PROJECT_ID
        
        result = self._make_request('free_mobile', params)
        
        if result:
            self.logger.log_phone_released(phone)
            return True
        else:
            self.logger.log_error(f"椰子云释放手机号失败: {phone}")
            return False
    
    def blacklist_phone(self, phone: str) -> bool:
        """拉黑手机号"""
        if not self.token:
            self.logger.log_error("椰子云未登录，无法拉黑手机号")
            return False
        
        params = {
            'token': self.token,
            'project_id': YEZI_PROJECT_ID,
            'phone_num': phone
        }
        
        # 如果使用专属取卡，需要添加special参数
        if YEZI_SPECIAL:
            params['special'] = YEZI_SPECIAL
        
        result = self._make_request('add_blacklist', params)
        
        if result:
            self.logger.log_phone_blacklisted(phone)
            return True
        else:
            self.logger.log_error(f"椰子云拉黑手机号失败: {phone}")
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
