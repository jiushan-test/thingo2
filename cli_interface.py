# -*- coding: utf-8 -*-
"""
命令行界面模块
提供用户友好的交互界面
"""

import os
import sys
import time
from datetime import datetime
from typing import Dict, List
from colorama import init, Fore, Back, Style
from log_manager import LogManager
from registration_core import RegistrationCore
from config import (
    TASK_COUNT, REGISTER_INTERVAL, SKIP_NIGHT, NIGHT_START_HOUR,
    NIGHT_END_HOUR, THREAD_COUNT, ENABLE_MULTI_PHONE_REGISTRATION,
    PARALLEL_PHONE_COUNT, SMS_POLL_TIMEOUT
)

# 初始化colorama
init(autoreset=True)


class Settings:
    """设置管理类"""
    
    def __init__(self):
        self.task_count = TASK_COUNT
        self.register_interval = REGISTER_INTERVAL
        self.skip_night = SKIP_NIGHT
        self.night_start_hour = NIGHT_START_HOUR
        self.night_end_hour = NIGHT_END_HOUR
        self.thread_count = THREAD_COUNT
        self.enable_multi_phone = ENABLE_MULTI_PHONE_REGISTRATION
        self.parallel_phone_count = PARALLEL_PHONE_COUNT
        self.sms_poll_timeout = SMS_POLL_TIMEOUT
    
    def save_to_config(self):
        """保存设置到配置文件（这里简化处理，实际可以写入配置文件）"""
        pass


class CLIInterface:
    """命令行界面类"""
    
    def __init__(self):
        self.log_manager = LogManager()
        self.registration_core = RegistrationCore()
        self.settings = Settings()
        self.running = True
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """打印程序头部"""
        print(Fore.CYAN + "=" * 60)
        print(Fore.CYAN + "           Thingo 自动注册系统 v1.0")
        print(Fore.CYAN + "=" * 60)
        print()
    
    def print_menu(self):
        """打印主菜单"""
        print(Fore.GREEN + "请选择操作：")
        print(Fore.YELLOW + "1. 开始注册")
        print(Fore.YELLOW + "2. 查看日志")
        print(Fore.YELLOW + "3. 设置")
        print(Fore.YELLOW + "0. 退出程序")
        print()
    
    def get_user_input(self, prompt: str, input_type: type = str, min_val=None, max_val=None):
        """获取用户输入并验证"""
        while True:
            try:
                user_input = input(Fore.WHITE + prompt)
                
                if input_type == int:
                    value = int(user_input)
                    if min_val is not None and value < min_val:
                        print(Fore.RED + f"输入值不能小于 {min_val}")
                        continue
                    if max_val is not None and value > max_val:
                        print(Fore.RED + f"输入值不能大于 {max_val}")
                        continue
                    return value
                elif input_type == float:
                    return float(user_input)
                elif input_type == bool:
                    return user_input.lower() in ['y', 'yes', '是', '1', 'true']
                else:
                    return user_input
                    
            except ValueError:
                print(Fore.RED + f"请输入有效的{input_type.__name__}类型值")
            except KeyboardInterrupt:
                print(Fore.YELLOW + "\n操作已取消")
                return None
    
    def is_night_time(self) -> bool:
        """检查是否为夜晚时段"""
        if not self.settings.skip_night:
            return False
        
        current_hour = datetime.now().hour
        start_hour = self.settings.night_start_hour
        end_hour = self.settings.night_end_hour
        
        if start_hour > end_hour:  # 跨天的情况，如23:00到9:00
            return current_hour >= start_hour or current_hour < end_hour
        else:  # 同一天的情况
            return start_hour <= current_hour < end_hour
    
    def wait_for_day_time(self):
        """等待白天时段"""
        while self.is_night_time():
            current_time = datetime.now().strftime('%H:%M:%S')
            print(Fore.YELLOW + f"当前时间 {current_time} 为夜晚时段，等待中...")
            time.sleep(60)  # 每分钟检查一次
    
    def show_registration_menu(self):
        """显示注册菜单"""
        self.clear_screen()
        self.print_header()
        
        # 检查系统状态
        print(Fore.CYAN + "正在检查系统状态...")
        status = self.registration_core.check_system_status()
        
        print(Fore.GREEN + "系统状态:")
        print(f"  接码平台连接: {'✓' if status['sms_platform_connected'] else '✗'}")
        print(f"  账户余额: {status['account_balance']:.2f} 元")
        print(f"  最大区号数量: {status['max_numbers']}")
        print(f"  系统就绪: {'✓' if status['system_ready'] else '✗'}")
        print()
        
        if not status['system_ready']:
            print(Fore.RED + "系统未就绪，无法开始注册！")
            input(Fore.WHITE + "按回车键返回主菜单...")
            return
        
        # 显示当前设置
        print(Fore.CYAN + "当前设置:")
        print(f"  任务数量: {self.settings.task_count}")
        print(f"  注册间隔: {self.settings.register_interval} 秒")
        print(f"  跳过夜晚: {'是' if self.settings.skip_night else '否'}")
        print(f"  线程数量: {self.settings.thread_count}")
        print(f"  多手机号并行: {'启用' if self.settings.enable_multi_phone else '禁用'}")
        if self.settings.enable_multi_phone:
            print(f"  并行手机号数量: {self.settings.parallel_phone_count}")
            print(f"  轮询超时时间: {self.settings.sms_poll_timeout} 秒")
        print()
        
        # 检查是否为夜晚时段
        if self.is_night_time():
            print(Fore.YELLOW + "当前为夜晚时段，是否继续？")
            continue_choice = self.get_user_input("继续注册 (y/n): ", bool)
            if not continue_choice:
                return
        
        print(Fore.GREEN + "注册选项:")
        print(Fore.YELLOW + "1. 注册单个账号")
        print(Fore.YELLOW + "2. 批量注册账号")
        print(Fore.YELLOW + "0. 返回主菜单")
        print()
        
        choice = self.get_user_input("请选择: ", int, 0, 2)
        if choice is None:
            return
        
        if choice == 1:
            self.register_single_account()
        elif choice == 2:
            self.register_multiple_accounts()
        elif choice == 0:
            return
    
    def register_single_account(self):
        """注册单个账号"""
        print(Fore.CYAN + "\n开始注册单个账号...")
        print(Fore.YELLOW + "注册过程中按 Ctrl+C 可以中断")
        print()
        
        try:
            result = self.registration_core.register_single_account()
            
            if result.success:
                print(Fore.GREEN + f"✓ 注册成功！")
                print(f"  手机号: {result.phone}")
                print(f"  归属地: {result.location}")
                print(f"  注册时间: {result.timestamp}")
            else:
                print(Fore.RED + f"✗ 注册失败: {result.error_reason}")
        
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n注册已被用户中断")
        
        input(Fore.WHITE + "\n按回车键继续...")
    
    def register_multiple_accounts(self):
        """批量注册账号"""
        print(Fore.CYAN + "\n批量注册设置:")
        
        # 获取注册数量
        count = self.get_user_input(f"注册数量 (默认 {self.settings.task_count}): ", int, 1, 1000)
        if count is None:
            return
        if count == 0:
            count = self.settings.task_count
        
        # 获取注册间隔
        interval = self.get_user_input(f"注册间隔/秒 (默认 {self.settings.register_interval}): ", int, 1, 3600)
        if interval is None:
            return
        if interval == 0:
            interval = self.settings.register_interval
        
        print(Fore.CYAN + f"\n将注册 {count} 个账号，间隔 {interval} 秒")
        print(Fore.YELLOW + "注册过程中按 Ctrl+C 可以中断")
        
        confirm = self.get_user_input("确认开始？(y/n): ", bool)
        if not confirm:
            return
        
        print()
        
        try:
            # 如果设置了跳过夜晚，先等待白天时段
            if self.settings.skip_night:
                self.wait_for_day_time()
            
            success_count, total_count, results = self.registration_core.register_multiple_accounts(count, interval)
            
            print(Fore.GREEN + f"\n批量注册完成！")
            print(f"  总尝试: {total_count}")
            print(f"  成功: {success_count}")
            print(f"  失败: {total_count - success_count}")
            print(f"  成功率: {(success_count/total_count*100):.1f}%")
        
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n批量注册已被用户中断")
        
        input(Fore.WHITE + "\n按回车键继续...")

    def show_log_menu(self):
        """显示日志菜单"""
        while True:
            self.clear_screen()
            self.print_header()

            print(Fore.GREEN + "日志查看选项:")
            print(Fore.YELLOW + "1. 查看每日统计")
            print(Fore.YELLOW + "2. 查看详细日志")
            print(Fore.YELLOW + "3. 查看统计信息")
            print(Fore.YELLOW + "4. 搜索记录")
            print(Fore.YELLOW + "5. 错误分析")
            print(Fore.YELLOW + "0. 返回主菜单")
            print()

            choice = self.get_user_input("请选择: ", int, 0, 5)
            if choice is None:
                continue

            if choice == 1:
                self.show_daily_summary()
            elif choice == 2:
                self.show_detailed_logs()
            elif choice == 3:
                self.show_statistics()
            elif choice == 4:
                self.search_records()
            elif choice == 5:
                self.show_error_analysis()
            elif choice == 0:
                break

    def show_daily_summary(self):
        """显示每日统计"""
        self.clear_screen()
        self.print_header()

        print(Fore.CYAN + "每日注册统计:")
        print()

        summary = self.log_manager.get_daily_summary()

        if not summary:
            print(Fore.YELLOW + "暂无注册记录")
        else:
            print(Fore.GREEN + f"{'日期':<12} {'成功':<8} {'失败':<8} {'总计':<8} {'成功率':<10}")
            print(Fore.GREEN + "-" * 50)

            for date in sorted(summary.keys(), reverse=True):
                data = summary[date]
                success_rate = (data['success'] / data['total'] * 100) if data['total'] > 0 else 0
                print(f"{date:<12} {data['success']:<8} {data['failed']:<8} {data['total']:<8} {success_rate:.1f}%")

        print()
        input(Fore.WHITE + "按回车键继续...")

    def show_detailed_logs(self):
        """显示详细日志"""
        self.clear_screen()
        self.print_header()

        print(Fore.CYAN + "查看详细日志:")

        # 获取日期
        date_str = self.get_user_input("请输入日期 (YYYY-MM-DD, 回车查看今天): ")
        if date_str is None:
            return

        if not date_str:
            date_str = datetime.now().strftime('%Y-%m-%d')

        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            print(Fore.RED + "日期格式错误，请使用 YYYY-MM-DD 格式")
            input(Fore.WHITE + "按回车键继续...")
            return

        records = self.log_manager.get_daily_records(date_str)

        if not records:
            print(Fore.YELLOW + f"日期 {date_str} 无注册记录")
        else:
            print(Fore.GREEN + f"\n{date_str} 的注册记录 (共 {len(records)} 条):")
            print()
            print(Fore.GREEN + f"{'时间':<10} {'手机号':<12} {'归属地':<15} {'状态':<8} {'失败原因'}")
            print(Fore.GREEN + "-" * 80)

            for record in records:
                time_part = record.timestamp.split(' ')[1]
                status_text = "成功" if record.status == 'success' else "失败"
                status_color = Fore.GREEN if record.status == 'success' else Fore.RED

                print(f"{time_part:<10} {record.phone:<12} {record.location:<15} " +
                      status_color + f"{status_text:<8}" + Fore.RESET + f" {record.error_reason}")

        print()
        input(Fore.WHITE + "按回车键继续...")

    def show_statistics(self):
        """显示统计信息"""
        self.clear_screen()
        self.print_header()

        print(Fore.CYAN + "统计信息:")

        # 获取统计天数
        days = self.get_user_input("统计天数 (默认30天): ", int, 1, 365)
        if days is None:
            return
        if days == 0:
            days = 30

        stats = self.log_manager.get_statistics(days)

        print(Fore.GREEN + f"\n最近 {stats['period_days']} 天的统计:")
        print(f"  总尝试次数: {stats['total_attempts']}")
        print(f"  成功注册: {stats['total_success']}")
        print(f"  失败次数: {stats['total_failed']}")
        print(f"  成功率: {stats['success_rate']}%")

        if stats['total_attempts'] > 0:
            avg_per_day = stats['total_attempts'] / stats['period_days']
            print(f"  平均每天尝试: {avg_per_day:.1f} 次")

        print()
        input(Fore.WHITE + "按回车键继续...")

    def search_records(self):
        """搜索记录"""
        self.clear_screen()
        self.print_header()

        print(Fore.CYAN + "搜索注册记录:")

        phone = self.get_user_input("请输入手机号 (支持部分匹配): ")
        if phone is None:
            return

        days = self.get_user_input("搜索天数 (默认30天): ", int, 1, 365)
        if days is None:
            return
        if days == 0:
            days = 30

        records = self.log_manager.search_records_by_phone(phone, days)

        if not records:
            print(Fore.YELLOW + f"未找到包含 '{phone}' 的注册记录")
        else:
            print(Fore.GREEN + f"\n找到 {len(records)} 条相关记录:")
            print()
            print(Fore.GREEN + f"{'时间':<20} {'手机号':<12} {'归属地':<15} {'状态':<8} {'失败原因'}")
            print(Fore.GREEN + "-" * 90)

            for record in records:
                status_text = "成功" if record.status == 'success' else "失败"
                status_color = Fore.GREEN if record.status == 'success' else Fore.RED

                print(f"{record.timestamp:<20} {record.phone:<12} {record.location:<15} " +
                      status_color + f"{status_text:<8}" + Fore.RESET + f" {record.error_reason}")

        print()
        input(Fore.WHITE + "按回车键继续...")

    def show_error_analysis(self):
        """显示错误分析"""
        self.clear_screen()
        self.print_header()

        print(Fore.CYAN + "错误原因分析:")

        days = self.get_user_input("分析天数 (默认7天): ", int, 1, 365)
        if days is None:
            return
        if days == 0:
            days = 7

        error_analysis = self.log_manager.get_error_analysis(days)

        if not error_analysis:
            print(Fore.YELLOW + f"最近 {days} 天无失败记录")
        else:
            print(Fore.GREEN + f"\n最近 {days} 天的错误统计:")
            print()
            print(Fore.GREEN + f"{'错误原因':<40} {'次数':<8}")
            print(Fore.GREEN + "-" * 50)

            # 按次数排序
            sorted_errors = sorted(error_analysis.items(), key=lambda x: x[1], reverse=True)
            for error_reason, count in sorted_errors:
                print(f"{error_reason:<40} {count:<8}")

        print()
        input(Fore.WHITE + "按回车键继续...")

    def show_settings_menu(self):
        """显示设置菜单"""
        while True:
            self.clear_screen()
            self.print_header()

            print(Fore.GREEN + "系统设置:")
            print()
            print(Fore.CYAN + "当前设置:")
            print(f"  1. 任务数量: {self.settings.task_count}")
            print(f"  2. 注册频率: {self.settings.register_interval} 秒")
            print(f"  3. 跳过夜晚时段: {'是' if self.settings.skip_night else '否'}")
            print(f"  4. 夜晚时段: {self.settings.night_start_hour}:00 - {self.settings.night_end_hour}:00")
            print(f"  5. 线程数量: {self.settings.thread_count}")
            print(f"  6. 多手机号并行: {'启用' if self.settings.enable_multi_phone else '禁用'}")
            if self.settings.enable_multi_phone:
                print(f"  7. 并行手机号数量: {self.settings.parallel_phone_count}")
                print(f"  8. 轮询超时时间: {self.settings.sms_poll_timeout} 秒")
            print()
            print(Fore.YELLOW + "9. 平台设置")
            print(Fore.YELLOW + "10. 重置为默认设置")
            print(Fore.YELLOW + "0. 返回主菜单")
            print()

            choice = self.get_user_input("请选择要修改的设置 (0-10): ", int, 0, 10)
            if choice is None:
                continue

            if choice == 1:
                self.modify_task_count()
            elif choice == 2:
                self.modify_register_interval()
            elif choice == 3:
                self.modify_skip_night()
            elif choice == 4:
                self.modify_night_hours()
            elif choice == 5:
                self.modify_thread_count()
            elif choice == 6:
                self.modify_multi_phone_setting()
            elif choice == 7:
                self.modify_parallel_phone_count()
            elif choice == 8:
                self.modify_sms_poll_timeout()
            elif choice == 9:
                self.show_platform_settings()
            elif choice == 10:
                self.reset_settings()
            elif choice == 0:
                break

    def modify_task_count(self):
        """修改任务数量"""
        print(Fore.CYAN + f"\n当前任务数量: {self.settings.task_count}")
        new_count = self.get_user_input("请输入新的任务数量 (1-1000): ", int, 1, 1000)
        if new_count is not None:
            self.settings.task_count = new_count
            print(Fore.GREEN + f"任务数量已设置为: {new_count}")
            time.sleep(1)

    def modify_register_interval(self):
        """修改注册频率"""
        print(Fore.CYAN + f"\n当前注册间隔: {self.settings.register_interval} 秒")
        new_interval = self.get_user_input("请输入新的注册间隔/秒 (1-3600): ", int, 1, 3600)
        if new_interval is not None:
            self.settings.register_interval = new_interval
            print(Fore.GREEN + f"注册间隔已设置为: {new_interval} 秒")
            time.sleep(1)

    def modify_skip_night(self):
        """修改跳过夜晚设置"""
        print(Fore.CYAN + f"\n当前跳过夜晚时段: {'是' if self.settings.skip_night else '否'}")
        new_skip = self.get_user_input("是否跳过夜晚时段? (y/n): ", bool)
        if new_skip is not None:
            self.settings.skip_night = new_skip
            print(Fore.GREEN + f"跳过夜晚时段已设置为: {'是' if new_skip else '否'}")
            time.sleep(1)

    def modify_night_hours(self):
        """修改夜晚时段"""
        print(Fore.CYAN + f"\n当前夜晚时段: {self.settings.night_start_hour}:00 - {self.settings.night_end_hour}:00")

        start_hour = self.get_user_input("请输入夜晚开始时间 (0-23): ", int, 0, 23)
        if start_hour is None:
            return

        end_hour = self.get_user_input("请输入夜晚结束时间 (0-23): ", int, 0, 23)
        if end_hour is None:
            return

        self.settings.night_start_hour = start_hour
        self.settings.night_end_hour = end_hour
        print(Fore.GREEN + f"夜晚时段已设置为: {start_hour}:00 - {end_hour}:00")
        time.sleep(1)

    def modify_thread_count(self):
        """修改线程数量"""
        print(Fore.CYAN + f"\n当前线程数量: {self.settings.thread_count}")
        new_count = self.get_user_input("请输入新的线程数量 (1-6): ", int, 1, 6)
        if new_count is not None:
            self.settings.thread_count = new_count
            print(Fore.GREEN + f"线程数量已设置为: {new_count}")
            time.sleep(1)

    def show_platform_settings(self):
        """显示平台设置菜单"""
        while True:
            self.clear_screen()
            print(Fore.GREEN + Style.BRIGHT + "平台设置")
            print("=" * 50)

            # 获取平台状态
            platform_status = self.registration_core.sms_client.get_platform_status()

            print(Fore.CYAN + "当前平台状态:")
            print(f"  当前平台: {platform_status['current_platform']}")
            print(f"  自动切换: {'启用' if platform_status['switching_enabled'] else '禁用'}")
            print(f"  可用平台: {', '.join(platform_status['available_platforms'])}")
            print()

            # 显示失败统计
            if platform_status['platform_failures']:
                print(Fore.YELLOW + "平台失败统计:")
                for platform, failures in platform_status['platform_failures'].items():
                    print(f"  {platform}: {failures} 次")
                print()

            print(Fore.YELLOW + "平台设置选项:")
            print(Fore.YELLOW + "1. 查看平台详细状态")
            print(Fore.YELLOW + "2. 手动切换平台")
            print(Fore.YELLOW + "3. 重置失败计数")
            print(Fore.YELLOW + "0. 返回设置菜单")
            print()

            choice = self.get_user_input("请选择: ", int, 0, 3)
            if choice is None:
                continue
            elif choice == 1:
                self.show_platform_details()
            elif choice == 2:
                self.manual_switch_platform()
            elif choice == 3:
                self.reset_platform_failures()
            elif choice == 0:
                break

    def show_platform_details(self):
        """显示平台详细状态"""
        self.clear_screen()
        print(Fore.GREEN + Style.BRIGHT + "平台详细状态")
        print("=" * 50)

        platform_status = self.registration_core.sms_client.get_platform_status()

        print(Fore.CYAN + f"当前使用平台: {platform_status['current_platform']}")
        print(f"自动切换功能: {'启用' if platform_status['switching_enabled'] else '禁用'}")
        print()

        print(Fore.YELLOW + "平台失败统计:")
        for platform in platform_status['available_platforms']:
            failures = platform_status['platform_failures'].get(platform, 0)
            status = "正常" if failures == 0 else f"失败 {failures} 次"
            print(f"  {platform:<12}: {status}")
        print()

        if platform_status['server_failures']:
            print(Fore.YELLOW + "服务器失败统计:")
            for server_key, failures in platform_status['server_failures'].items():
                print(f"  {server_key:<30}: {failures} 次")
            print()

        input(Fore.WHITE + "按回车键继续...")

    def manual_switch_platform(self):
        """手动切换平台"""
        platform_status = self.registration_core.sms_client.get_platform_status()
        available_platforms = platform_status['available_platforms']
        current_platform = platform_status['current_platform']

        print(Fore.CYAN + f"\n当前平台: {current_platform}")
        print(Fore.YELLOW + "可用平台:")

        other_platforms = [p for p in available_platforms if p != current_platform]
        if not other_platforms:
            print(Fore.RED + "没有其他可用平台")
            time.sleep(2)
            return

        for i, platform in enumerate(other_platforms, 1):
            platform_name = "好助码" if platform == "haozhuma" else "椰子云"
            print(f"  {i}. {platform} ({platform_name})")

        choice = self.get_user_input(f"请选择要切换的平台 (1-{len(other_platforms)}): ", int, 1, len(other_platforms))
        if choice is not None:
            target_platform = other_platforms[choice - 1]
            target_name = "好助码" if target_platform == "haozhuma" else "椰子云"

            print(Fore.YELLOW + f"正在切换到 {target_platform} ({target_name}) 平台...")

            # 执行动态切换
            success = self.registration_core.sms_client.manual_switch_platform(target_platform)

            if success:
                print(Fore.GREEN + f"✅ 平台切换成功！")
                print(Fore.CYAN + f"当前平台: {target_platform} ({target_name})")

                # 尝试登录新平台验证
                print(Fore.YELLOW + "正在验证新平台连接...")
                if self.registration_core.sms_client.login():
                    print(Fore.GREEN + "✅ 新平台连接成功！")
                else:
                    print(Fore.RED + "⚠️  新平台连接失败，但切换已完成")
            else:
                print(Fore.RED + "❌ 平台切换失败")

            time.sleep(3)

    def reset_platform_failures(self):
        """重置平台失败计数"""
        confirm = self.get_user_input("确认重置所有平台的失败计数? (y/n): ", bool)
        if confirm:
            # 重置失败计数
            for platform in self.registration_core.sms_client.platforms.keys():
                self.registration_core.sms_client.failure_tracker.reset_failures(platform)

            print(Fore.GREEN + "所有平台失败计数已重置")
            time.sleep(1)

    def reset_settings(self):
        """重置设置"""
        confirm = self.get_user_input("确认重置所有设置为默认值? (y/n): ", bool)
        if confirm:
            self.settings = Settings()
            print(Fore.GREEN + "所有设置已重置为默认值")
            time.sleep(1)

    def run(self):
        """运行主程序"""
        try:
            while self.running:
                self.clear_screen()
                self.print_header()
                self.print_menu()

                choice = self.get_user_input("请选择操作 (0-3): ", int, 0, 3)
                if choice is None:
                    continue

                if choice == 1:
                    self.show_registration_menu()
                elif choice == 2:
                    self.show_log_menu()
                elif choice == 3:
                    self.show_settings_menu()
                elif choice == 0:
                    print(Fore.YELLOW + "感谢使用 Thingo 自动注册系统！")
                    print(Fore.CYAN + "正在清理资源...")
                    # 清理注册核心的定时器
                    self.registration_core.cleanup_phone_timers()
                    self.running = False

        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n程序已被用户中断")
            print(Fore.CYAN + "正在清理资源...")
            # 清理注册核心的定时器
            self.registration_core.cleanup_phone_timers()
        except Exception as e:
            print(Fore.RED + f"程序运行出错: {e}")
            # 即使出错也要清理资源
            try:
                self.registration_core.cleanup_phone_timers()
            except:
                pass
        finally:
            print(Fore.CYAN + "程序已退出")

    def modify_multi_phone_setting(self):
        """修改多手机号并行设置"""
        self.clear_screen()
        self.print_header()

        print(Fore.GREEN + "多手机号并行注册设置")
        print()
        print(Fore.CYAN + "功能说明:")
        print("  启用后，系统会同时获取多个手机号并行发送验证码")
        print("  这样可以提高注册成功率，减少等待时间")
        print("  适合在网络环境良好、平台稳定的情况下使用")
        print()
        print(f"当前状态: {'启用' if self.settings.enable_multi_phone else '禁用'}")
        print()

        choice = self.get_user_input("是否启用多手机号并行注册？(1=启用, 0=禁用): ", int, 0, 1)
        if choice is not None:
            self.settings.enable_multi_phone = bool(choice)
            status = "启用" if self.settings.enable_multi_phone else "禁用"
            print(Fore.GREEN + f"✓ 多手机号并行注册已{status}")

            # 如果启用了多手机号，提示设置并行数量
            if self.settings.enable_multi_phone:
                print(Fore.YELLOW + "建议接下来设置并行手机号数量")

            time.sleep(2)

    def modify_parallel_phone_count(self):
        """修改并行手机号数量"""
        if not self.settings.enable_multi_phone:
            self.clear_screen()
            self.print_header()
            print(Fore.RED + "多手机号并行功能未启用")
            print(Fore.YELLOW + "请先启用多手机号并行功能")
            time.sleep(2)
            return

        self.clear_screen()
        self.print_header()

        print(Fore.GREEN + "并行手机号数量设置")
        print()
        print(Fore.CYAN + "设置说明:")
        print("  建议设置为 2-5 个手机号")
        print("  数量越多成功率越高，但消耗的手机号也越多")
        print("  推荐设置: 3个手机号")
        print()
        print(f"当前设置: {self.settings.parallel_phone_count} 个手机号")
        print()

        new_count = self.get_user_input("请输入并行手机号数量 (2-10): ", int, 2, 10)
        if new_count is not None:
            self.settings.parallel_phone_count = new_count
            print(Fore.GREEN + f"✓ 并行手机号数量已设置为: {new_count}")
            time.sleep(2)

    def modify_sms_poll_timeout(self):
        """修改轮询超时时间"""
        if not self.settings.enable_multi_phone:
            self.clear_screen()
            self.print_header()
            print(Fore.RED + "多手机号并行功能未启用")
            print(Fore.YELLOW + "请先启用多手机号并行功能")
            time.sleep(2)
            return

        self.clear_screen()
        self.print_header()

        print(Fore.GREEN + "轮询超时时间设置")
        print()
        print(Fore.CYAN + "设置说明:")
        print("  轮询超时时间决定每组手机号的等待时间")
        print("  时间越长，手机号利用率越高，但注册速度越慢")
        print("  时间越短，注册速度越快，但可能浪费手机号")
        print("  推荐设置: 60-120秒")
        print()
        print(f"当前设置: {self.settings.sms_poll_timeout} 秒")
        print()

        new_timeout = self.get_user_input("请输入轮询超时时间 (30-300秒): ", int, 30, 300)
        if new_timeout is not None:
            self.settings.sms_poll_timeout = new_timeout
            print(Fore.GREEN + f"✓ 轮询超时时间已设置为: {new_timeout} 秒")
            time.sleep(2)


def main():
    """主函数"""
    try:
        cli = CLIInterface()
        cli.run()
    except Exception as e:
        print(Fore.RED + f"程序启动失败: {e}")
        input("按回车键退出...")


if __name__ == "__main__":
    main()
