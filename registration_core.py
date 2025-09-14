# -*- coding: utf-8 -*-
"""
核心注册逻辑模块
实现完整的自动注册流程
"""

import time
import random
import threading
from datetime import datetime
from typing import Dict, Optional, Tuple, List
from platform_manager import MultiPlatformSmsClient
from thingo_api import ThingoRegistrationManager
from logger_config import get_register_logger
from config import (
    SMS_TIMEOUT, SMS_CHECK_INTERVAL, MAX_RETRY_COUNT,
    RETRY_INTERVAL, REGISTER_INTERVAL, PHONE_RELEASE_DELAY,
    ENABLE_MULTI_PHONE_REGISTRATION, PARALLEL_PHONE_COUNT,
    SMS_POLL_MAX_ATTEMPTS, SMS_POLL_INTERVAL, SMS_POLL_TIMEOUT,
    USE_FIRST_CODE_IMMEDIATELY
)


class RegistrationResult:
    """注册结果类"""
    
    def __init__(self, success: bool, phone: str = "", location: str = "", 
                 error_reason: str = "", user_info: Dict = None):
        self.success = success
        self.phone = phone
        self.location = location
        self.error_reason = error_reason
        self.user_info = user_info or {}
        self.timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')


class RegistrationCore:
    """注册核心逻辑类"""
    
    def __init__(self):
        self.sms_client = MultiPlatformSmsClient()
        self.thingo_manager = ThingoRegistrationManager()
        self.logger = get_register_logger()
        self.is_logged_in = False
        self.phone_timers = {}  # 存储手机号的定时器
    
    def initialize(self) -> bool:
        """初始化，登录接码平台"""
        self.logger.log_info("正在初始化注册系统...")
        
        # 登录接码平台
        if not self.sms_client.login():
            self.logger.log_error("接码平台登录失败")
            return False
        
        # 检查账户信息
        account_info = self.sms_client.get_account_info()
        if not account_info:
            self.logger.log_error("获取账户信息失败或余额不足")
            return False
        
        self.is_logged_in = True
        self.logger.log_info("注册系统初始化成功")
        return True
    
    def _wait_for_sms_code(self, phone: str) -> Optional[str]:
        """等待并获取验证码"""
        self.logger.log_info(f"等待获取验证码: {phone}")
        
        start_time = time.time()
        while time.time() - start_time < SMS_TIMEOUT:
            # 尝试获取验证码
            sms_code = self.sms_client.get_sms_code(phone)
            if sms_code:
                return sms_code
            
            # 等待一段时间后重试
            time.sleep(SMS_CHECK_INTERVAL)
        
        self.logger.log_error(f"获取验证码超时: {phone}")
        return None

    def _schedule_phone_release(self, phone: str):
        """安排手机号的延迟释放拉黑"""
        def delayed_release():
            try:
                self.logger.log_info(f"延迟释放拉黑号码: {phone} (获取号码后{PHONE_RELEASE_DELAY}秒)")
                self.sms_client.release_and_blacklist_phone(phone)
                # 从定时器字典中移除
                if phone in self.phone_timers:
                    del self.phone_timers[phone]
            except Exception as e:
                self.logger.log_error(f"延迟释放拉黑号码失败: {phone}", e)

        # 创建定时器
        timer = threading.Timer(PHONE_RELEASE_DELAY, delayed_release)
        self.phone_timers[phone] = timer
        timer.start()

        self.logger.log_info(f"已安排号码延迟释放: {phone}, {PHONE_RELEASE_DELAY}秒后执行")

    def _cancel_phone_release(self, phone: str):
        """取消手机号的延迟释放（如果需要立即释放）"""
        if phone in self.phone_timers:
            timer = self.phone_timers[phone]
            timer.cancel()
            del self.phone_timers[phone]
            self.logger.log_info(f"已取消号码延迟释放: {phone}")

    def cleanup_phone_timers(self):
        """清理所有未完成的手机号定时器"""
        if self.phone_timers:
            self.logger.log_info(f"正在清理 {len(self.phone_timers)} 个未完成的号码定时器...")
            for phone, timer in list(self.phone_timers.items()):
                timer.cancel()
                self.logger.log_info(f"已取消号码定时器: {phone}")
            self.phone_timers.clear()
            self.logger.log_info("所有号码定时器已清理完成")
    
    def _perform_single_registration(self) -> RegistrationResult:
        """执行单次注册流程"""
        phone_info = None
        
        try:
            # 第一步：获取手机号
            self.logger.log_info("正在获取手机号...")
            phone_info = self.sms_client.get_phone_number()
            if not phone_info:
                return RegistrationResult(False, error_reason="获取手机号失败")
            
            phone = phone_info['phone']
            location = phone_info['location']

            self.logger.log_start_register(phone, location)

            # 安排延迟释放拉黑（获取号码后开始计时）
            self._schedule_phone_release(phone)
            
            # 第二步：发送验证码
            self.logger.log_info(f"正在发送验证码到: {phone}")
            if not self.thingo_manager.send_verification_code(phone):
                error_reason = "发送验证码失败"
                self.logger.log_register_failed(phone, location, error_reason)
                return RegistrationResult(False, phone, location, error_reason)
            
            # 第三步：等待并获取验证码
            sms_code = self._wait_for_sms_code(phone)
            if not sms_code:
                error_reason = "获取验证码超时"
                self.logger.log_register_failed(phone, location, error_reason)
                return RegistrationResult(False, phone, location, error_reason)
            
            # 第四步：注册账号
            self.logger.log_info(f"正在注册账号: {phone}")
            success, user_info = self.thingo_manager.register_with_phone_and_code(phone, sms_code)
            
            if success:
                self.logger.log_register_success(phone, location)
                return RegistrationResult(True, phone, location, user_info=user_info)
            else:
                error_reason = "注册账号失败"
                self.logger.log_register_failed(phone, location, error_reason)
                return RegistrationResult(False, phone, location, error_reason)
        
        except Exception as e:
            error_reason = f"注册过程异常: {str(e)}"
            phone = phone_info['phone'] if phone_info else ""
            location = phone_info['location'] if phone_info else ""
            
            self.logger.log_error(f"注册过程发生异常: {phone}", e)
            return RegistrationResult(False, phone, location, error_reason)
        
        finally:
            # 注意：现在使用延迟释放拉黑机制，不在这里立即释放
            # 号码会在获取后PHONE_RELEASE_DELAY秒后自动释放拉黑
            pass
    
    def register_single_account(self) -> RegistrationResult:
        """注册单个账号（支持多手机号并行策略）"""
        if not self.is_logged_in:
            if not self.initialize():
                return RegistrationResult(False, error_reason="系统初始化失败")

        # 根据配置选择注册策略
        if ENABLE_MULTI_PHONE_REGISTRATION:
            return self._register_with_multiple_phones()
        else:
            return self._register_with_single_phone()

    def _register_with_single_phone(self) -> RegistrationResult:
        """传统的单手机号注册方式（带重试机制）"""
        # 重试机制
        for attempt in range(MAX_RETRY_COUNT):
            self.logger.log_info(f"开始第 {attempt + 1} 次注册尝试")

            result = self._perform_single_registration()

            if result.success:
                self.logger.log_info(f"注册成功: {result.phone}")
                return result
            else:
                self.logger.log_warning(f"第 {attempt + 1} 次注册尝试失败: {result.error_reason}")

                # 如果不是最后一次尝试，等待一段时间后重试
                if attempt < MAX_RETRY_COUNT - 1:
                    self.logger.log_info(f"等待 {RETRY_INTERVAL} 秒后重试...")
                    time.sleep(RETRY_INTERVAL)

        # 所有重试都失败
        self.logger.log_error(f"经过 {MAX_RETRY_COUNT} 次尝试后注册失败")
        return RegistrationResult(False, error_reason=f"经过 {MAX_RETRY_COUNT} 次重试后仍然失败")

    def _register_with_multiple_phones(self) -> RegistrationResult:
        """多手机号并行注册策略 - 支持多组号码轮询"""
        try:
            self.logger.log_info(f"开始多手机号并行注册策略，每组 {PARALLEL_PHONE_COUNT} 个手机号")

            # 使用多组号码策略，最多尝试3组
            max_groups = 3
            all_active_phones = []  # 存储所有活跃的手机号

            for group_num in range(1, max_groups + 1):
                self.logger.log_info(f"开始获取第 {group_num} 组手机号")

                # 第一步：获取新的一组手机号
                phones_info = self._get_multiple_phones(PARALLEL_PHONE_COUNT)
                if not phones_info:
                    self.logger.log_warning(f"第 {group_num} 组手机号获取失败")
                    if not all_active_phones:
                        # 如果没有任何活跃号码，尝试切换平台或降低要求
                        if group_num == 1:
                            self.logger.log_error("第一组无法获取任何手机号，可能需要切换平台或稍后重试")
                            return RegistrationResult(False, error_reason="无法获取手机号，平台可能暂时无可用号码")
                        continue  # 如果没有任何活跃号码，尝试下一组
                else:
                    self.logger.log_info(f"成功获取第 {group_num} 组 {len(phones_info)} 个手机号")

                    # 如果获取到的手机号数量少于预期，调整策略
                    if len(phones_info) < PARALLEL_PHONE_COUNT:
                        self.logger.log_info(f"获取到的手机号数量 ({len(phones_info)}) 少于目标数量 ({PARALLEL_PHONE_COUNT})，继续处理")

                    # 第二步：并行发送验证码
                    sent_phones = self._send_verification_codes_parallel(phones_info)
                    if sent_phones:
                        all_active_phones.extend(sent_phones)
                        self.logger.log_info(f"第 {group_num} 组成功发送验证码到 {len(sent_phones)} 个手机号")

                # 第三步：轮询当前所有活跃的手机号
                if all_active_phones:
                    self.logger.log_info(f"开始轮询 {len(all_active_phones)} 个活跃手机号，轮询时间 {SMS_POLL_TIMEOUT} 秒")

                    result = self._poll_phones_with_timeout(all_active_phones, SMS_POLL_TIMEOUT)
                    if result.success:
                        # 注册成功，清理所有其他号码
                        self._cleanup_all_unused_phones(all_active_phones, result.phone)
                        return result

                    # 清理超时或失效的号码
                    all_active_phones = self._cleanup_expired_phones(all_active_phones)

                    if group_num < max_groups:
                        self.logger.log_info(f"第 {group_num} 组轮询完成，准备获取下一组号码")

            # 所有组都尝试完毕，仍未成功
            if all_active_phones:
                self._cleanup_all_unused_phones(all_active_phones, "")

            self.logger.log_error(f"尝试 {max_groups} 组手机号后仍未成功注册")
            return RegistrationResult(False, error_reason=f"尝试 {max_groups} 组手机号后仍未成功注册")

        except Exception as e:
            self.logger.log_error("多手机号并行注册异常", e)
            return RegistrationResult(False, error_reason=f"注册异常: {str(e)}")
    
    def register_multiple_accounts(self, count: int, interval: int = None) -> Tuple[int, int, List[RegistrationResult]]:
        """注册多个账号"""
        if interval is None:
            interval = REGISTER_INTERVAL
        
        success_count = 0
        total_count = 0
        results = []
        
        self.logger.log_info(f"开始批量注册，目标数量: {count}, 间隔: {interval}秒")
        
        for i in range(count):
            self.logger.log_info(f"正在注册第 {i + 1}/{count} 个账号")
            
            result = self.register_single_account()
            results.append(result)
            total_count += 1
            
            if result.success:
                success_count += 1
                self.logger.log_info(f"当前进度: 成功 {success_count}/{total_count}")
            else:
                self.logger.log_warning(f"当前进度: 成功 {success_count}/{total_count}, 最新失败原因: {result.error_reason}")
            
            # 如果不是最后一个，等待间隔时间
            if i < count - 1:
                self.logger.log_info(f"等待 {interval} 秒后继续...")
                time.sleep(interval)
        
        self.logger.log_task_completed(success_count, total_count)
        return success_count, total_count, results

    def _get_multiple_phones(self, count: int) -> List[Dict]:
        """获取多个手机号 - 优化版本，支持平台限制"""
        phones_info = []
        max_attempts_per_phone = 3  # 每个手机号最多尝试3次
        consecutive_failures = 0  # 连续失败次数
        max_consecutive_failures = 5  # 最大连续失败次数

        for i in range(count):
            success = False
            for attempt in range(max_attempts_per_phone):
                try:
                    if attempt == 0:
                        self.logger.log_info(f"正在获取第 {i+1} 个手机号...")
                    else:
                        self.logger.log_info(f"正在重试获取第 {i+1} 个手机号 (第{attempt+1}次尝试)...")

                    phone_info = self.sms_client.get_phone_number()
                    if phone_info:
                        phones_info.append(phone_info)
                        phone = phone_info['phone']
                        location = phone_info.get('location', '未知')
                        platform = phone_info.get('platform', '未知')

                        self.logger.log_info(f"获取手机号 {i+1}: {phone}, 归属地: {location}, 平台: {platform}")

                        # 安排延迟释放拉黑
                        self._schedule_phone_release(phone)
                        success = True
                        consecutive_failures = 0  # 重置连续失败计数
                        break
                    else:
                        consecutive_failures += 1
                        if attempt < max_attempts_per_phone - 1:
                            self.logger.log_warning(f"获取第 {i+1} 个手机号失败，等待1秒后重试...")
                            time.sleep(1)  # 短暂等待后重试

                except Exception as e:
                    consecutive_failures += 1
                    self.logger.log_error(f"获取第 {i+1} 个手机号异常 (第{attempt+1}次尝试)", e)
                    if attempt < max_attempts_per_phone - 1:
                        time.sleep(1)  # 短暂等待后重试

            if not success:
                self.logger.log_warning(f"获取第 {i+1} 个手机号失败，已尝试 {max_attempts_per_phone} 次")

                # 检查是否连续失败过多
                if consecutive_failures >= max_consecutive_failures:
                    self.logger.log_warning(f"连续失败 {consecutive_failures} 次，可能平台暂时无可用号码")
                    if len(phones_info) > 0:
                        self.logger.log_info(f"已获取到 {len(phones_info)} 个手机号，停止继续获取")
                        break
                    else:
                        self.logger.log_error("无法获取任何手机号，平台可能暂时无可用号码")
                        break

        if phones_info:
            self.logger.log_info(f"成功获取 {len(phones_info)} 个手机号 (目标: {count})")
        else:
            self.logger.log_error("未能获取到任何手机号")

        return phones_info

    def _send_verification_codes_parallel(self, phones_info: List[Dict]) -> List[Dict]:
        """并行发送验证码到多个手机号"""
        sent_phones = []

        for phone_info in phones_info:
            phone = phone_info['phone']
            try:
                self.logger.log_info(f"正在发送验证码到: {phone}")
                if self.thingo_manager.send_verification_code(phone):
                    sent_phones.append(phone_info)
                    self.logger.log_info(f"验证码发送成功: {phone}")
                else:
                    self.logger.log_warning(f"验证码发送失败: {phone}")

            except Exception as e:
                self.logger.log_error(f"发送验证码异常 - 手机号: {phone}", e)

        return sent_phones

    def _poll_phones_with_timeout(self, phones_info: List[Dict], timeout_seconds: int) -> RegistrationResult:
        """基于时间的手机号轮询策略 - 收集所有验证码后选择最佳的注册"""
        import time

        start_time = time.time()
        self.logger.log_info(f"开始基于时间的轮询，{len(phones_info)} 个手机号，超时时间 {timeout_seconds} 秒")

        # 存储收到的验证码
        received_codes = {}  # {phone: {'code': code, 'time': receive_time, 'info': phone_info}}

        attempt = 0
        while time.time() - start_time < timeout_seconds:
            attempt += 1
            elapsed_time = int(time.time() - start_time)
            self.logger.log_info(f"第 {attempt} 次轮询验证码... (已用时 {elapsed_time}/{timeout_seconds} 秒)")

            # 检查每个手机号是否收到验证码
            for phone_info in phones_info[:]:  # 使用切片创建副本
                phone = phone_info['phone']

                # 如果这个号码已经收到验证码，跳过
                if phone in received_codes:
                    continue

                try:
                    # 尝试获取验证码
                    verification_code = self.sms_client.get_sms_code(phone)
                    if verification_code:
                        receive_time = time.time()
                        received_codes[phone] = {
                            'code': verification_code,
                            'time': receive_time,
                            'info': phone_info
                        }
                        elapsed_receive = int(receive_time - start_time)
                        self.logger.log_info(f"收到验证码: {phone} -> {verification_code} (用时 {elapsed_receive} 秒)")

                        # 根据配置决定是否立即使用第一个验证码
                        if USE_FIRST_CODE_IMMEDIATELY and len(received_codes) == 1:
                            self.logger.log_info(f"配置为立即使用第一个验证码，开始注册: {phone}")
                            result = self._try_register_with_code(phone_info, verification_code)
                            if result.success:
                                self.logger.log_info(f"使用第一个验证码注册成功")
                                return result
                            else:
                                # 注册失败，移除这个验证码，继续等待
                                self.logger.log_warning(f"第一个验证码注册失败: {phone}，继续等待其他验证码")
                                del received_codes[phone]
                        else:
                            # 记录验证码但不立即注册，等待轮询时间结束
                            self.logger.log_info(f"验证码已记录，等待轮询时间结束后统一处理")

                except Exception as e:
                    self.logger.log_error(f"获取验证码异常 - 手机号: {phone}", e)

            # 显示当前收到的验证码数量，但继续等待
            if received_codes:
                self.logger.log_info(f"当前已收到 {len(received_codes)} 个验证码，继续等待轮询时间结束")

            # 等待下次轮询
            time.sleep(SMS_POLL_INTERVAL)

        # 轮询超时，尝试使用收到的任何验证码
        elapsed_time = int(time.time() - start_time)
        self.logger.log_warning(f"轮询超时 ({elapsed_time} 秒)，收到 {len(received_codes)} 个验证码")

        if received_codes:
            # 尝试使用收到的验证码进行注册
            for phone, code_data in received_codes.items():
                self.logger.log_info(f"轮询超时，尝试使用验证码注册: {phone}")
                result = self._try_register_with_code(code_data['info'], code_data['code'])
                if result.success:
                    return result

        return RegistrationResult(False, error_reason=f"轮询超时 ({elapsed_time} 秒)，无可用验证码")

    def _try_register_with_code(self, phone_info: Dict, verification_code: str) -> RegistrationResult:
        """尝试使用验证码注册"""
        phone = phone_info['phone']
        location = phone_info.get('location', '未知')

        try:
            self.logger.log_info(f"正在注册账号: {phone}")
            success, user_info = self.thingo_manager.register_with_phone_and_code(phone, verification_code)

            if success:
                # 注册成功
                self.logger.log_register_success(phone, location)
                return RegistrationResult(True, phone, location, user_info=user_info)
            else:
                self.logger.log_warning(f"注册失败: {phone}")
                return RegistrationResult(False, error_reason=f"注册失败: {phone}")

        except Exception as e:
            self.logger.log_error(f"注册过程异常 - 手机号: {phone}", e)
            return RegistrationResult(False, error_reason=f"注册异常: {phone} - {str(e)}")

    def _cleanup_expired_phones(self, phones_info: List[Dict]) -> List[Dict]:
        """清理过期或失效的手机号，返回仍然活跃的手机号列表"""
        # 这里可以添加更复杂的逻辑来判断哪些号码应该被清理
        # 目前简单地保留所有号码，让它们继续参与下一轮轮询
        active_phones = []

        for phone_info in phones_info:
            phone = phone_info['phone']
            # 可以在这里添加判断逻辑，比如检查号码是否还有效
            # 目前保留所有号码
            active_phones.append(phone_info)

        if len(active_phones) < len(phones_info):
            cleaned_count = len(phones_info) - len(active_phones)
            self.logger.log_info(f"清理了 {cleaned_count} 个过期手机号，剩余 {len(active_phones)} 个活跃号码")

        return active_phones

    def _cleanup_all_unused_phones(self, phones_info: List[Dict], used_phone: str):
        """清理所有未使用的手机号"""
        for phone_info in phones_info:
            phone = phone_info['phone']
            if phone != used_phone:
                try:
                    # 取消延迟释放定时器
                    self._cancel_phone_release(phone)
                    # 立即释放号码（不拉黑，因为没有使用）
                    self.sms_client.release_phone(phone)
                    self.logger.log_info(f"清理未使用的手机号: {phone}")
                except Exception as e:
                    self.logger.log_error(f"清理手机号失败: {phone}", e)

    def _cleanup_unused_phones(self, phones_info: List[Dict], used_phone: str):
        """清理未使用的手机号"""
        for phone_info in phones_info:
            phone = phone_info['phone']
            if phone != used_phone:
                try:
                    # 取消延迟释放定时器
                    self._cancel_phone_release(phone)
                    # 立即释放号码（不拉黑，因为没有使用）
                    self.sms_client.release_phone(phone)
                    self.logger.log_info(f"清理未使用的手机号: {phone}")
                except Exception as e:
                    self.logger.log_error(f"清理手机号失败: {phone}", e)
    
    def check_system_status(self) -> Dict:
        """检查系统状态"""
        status = {
            'sms_platform_connected': False,
            'account_balance': 0.0,
            'max_numbers': 0,
            'system_ready': False
        }
        
        try:
            # 检查接码平台连接
            if not self.is_logged_in:
                if self.sms_client.login():
                    self.is_logged_in = True
            
            if self.is_logged_in:
                status['sms_platform_connected'] = True
                
                # 获取账户信息
                account_info = self.sms_client.get_account_info()
                if account_info:
                    status['account_balance'] = account_info['balance']
                    status['max_numbers'] = account_info['max_numbers']
                    status['system_ready'] = True
        
        except Exception as e:
            self.logger.log_error("检查系统状态时发生异常", e)
        
        return status
