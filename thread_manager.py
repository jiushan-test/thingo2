# -*- coding: utf-8 -*-
"""
多线程任务管理模块
实现多线程注册功能和任务调度
"""

import threading
import time
import queue
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from registration_core import RegistrationCore, RegistrationResult
from logger_config import get_register_logger
from config import NIGHT_START_HOUR, NIGHT_END_HOUR


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self):
        self.logger = get_register_logger()
        self.is_running = False
        self.pause_event = threading.Event()
        self.stop_event = threading.Event()
        self.pause_event.set()  # 初始状态为运行
    
    def is_night_time(self, night_start: int, night_end: int) -> bool:
        """检查是否为夜晚时段"""
        current_hour = datetime.now().hour
        
        if night_start > night_end:  # 跨天的情况，如23:00到9:00
            return current_hour >= night_start or current_hour < night_end
        else:  # 同一天的情况
            return night_start <= current_hour < night_end
    
    def wait_for_day_time(self, night_start: int, night_end: int):
        """等待白天时段"""
        while self.is_night_time(night_start, night_end) and not self.stop_event.is_set():
            current_time = datetime.now().strftime('%H:%M:%S')
            self.logger.log_info(f"当前时间 {current_time} 为夜晚时段，等待中...")
            time.sleep(60)  # 每分钟检查一次
    
    def pause(self):
        """暂停任务"""
        self.pause_event.clear()
        self.logger.log_info("任务调度已暂停")
    
    def resume(self):
        """恢复任务"""
        self.pause_event.set()
        self.logger.log_info("任务调度已恢复")
    
    def stop(self):
        """停止任务"""
        self.stop_event.set()
        self.pause_event.set()  # 确保线程不会被阻塞
        self.logger.log_info("任务调度已停止")
    
    def wait_if_paused(self):
        """如果暂停则等待"""
        self.pause_event.wait()
    
    def is_stopped(self) -> bool:
        """检查是否已停止"""
        return self.stop_event.is_set()


class ThreadSafeCounter:
    """线程安全计数器"""
    
    def __init__(self, initial_value: int = 0):
        self._value = initial_value
        self._lock = threading.Lock()
    
    def increment(self) -> int:
        """增加计数并返回新值"""
        with self._lock:
            self._value += 1
            return self._value
    
    def get_value(self) -> int:
        """获取当前值"""
        with self._lock:
            return self._value
    
    def set_value(self, value: int):
        """设置值"""
        with self._lock:
            self._value = value


class MultiThreadRegistrationManager:
    """多线程注册管理器"""
    
    def __init__(self, thread_count: int = 1):
        self.thread_count = max(1, min(thread_count, 6))  # 限制线程数量在1-6之间
        self.logger = get_register_logger()
        self.scheduler = TaskScheduler()
        
        # 计数器
        self.success_counter = ThreadSafeCounter()
        self.total_counter = ThreadSafeCounter()
        
        # 结果存储
        self.results_queue = queue.Queue()
        self.results_lock = threading.Lock()
        self.all_results = []
    
    def _worker_thread(self, worker_id: int, task_count: int, interval: int, 
                      skip_night: bool, night_start: int, night_end: int) -> List[RegistrationResult]:
        """工作线程函数"""
        thread_results = []
        registration_core = RegistrationCore()
        
        self.logger.log_info(f"工作线程 {worker_id} 启动")
        
        # 初始化注册核心
        if not registration_core.initialize():
            self.logger.log_error(f"工作线程 {worker_id} 初始化失败")
            return thread_results
        
        completed_tasks = 0
        
        while completed_tasks < task_count and not self.scheduler.is_stopped():
            try:
                # 检查是否暂停
                self.scheduler.wait_if_paused()
                
                if self.scheduler.is_stopped():
                    break
                
                # 检查夜晚时段
                if skip_night and self.scheduler.is_night_time(night_start, night_end):
                    self.logger.log_night_skip()
                    self.scheduler.wait_for_day_time(night_start, night_end)
                    continue
                
                # 执行注册
                self.logger.log_info(f"线程 {worker_id} 开始第 {completed_tasks + 1} 次注册")
                result = registration_core.register_single_account()
                
                # 更新计数器
                total_count = self.total_counter.increment()
                if result.success:
                    success_count = self.success_counter.increment()
                    self.logger.log_info(f"线程 {worker_id} 注册成功，总进度: {success_count}/{total_count}")
                else:
                    success_count = self.success_counter.get_value()
                    self.logger.log_warning(f"线程 {worker_id} 注册失败，总进度: {success_count}/{total_count}")
                
                # 存储结果
                thread_results.append(result)
                self.results_queue.put(result)
                
                completed_tasks += 1
                
                # 如果不是最后一个任务，等待间隔时间
                if completed_tasks < task_count and not self.scheduler.is_stopped():
                    self.logger.log_info(f"线程 {worker_id} 等待 {interval} 秒后继续...")
                    
                    # 分段等待，以便能够响应停止信号
                    wait_time = 0
                    while wait_time < interval and not self.scheduler.is_stopped():
                        time.sleep(min(1, interval - wait_time))
                        wait_time += 1
                        self.scheduler.wait_if_paused()
            
            except Exception as e:
                self.logger.log_error(f"工作线程 {worker_id} 发生异常", e)
                break
        
        self.logger.log_info(f"工作线程 {worker_id} 完成，执行了 {completed_tasks} 个任务")
        return thread_results
    
    def register_multiple_accounts_threaded(self, total_count: int, interval: int = 30,
                                          skip_night: bool = True, night_start: int = 23,
                                          night_end: int = 9) -> tuple:
        """多线程注册多个账号"""
        self.logger.log_info(f"开始多线程注册，总数量: {total_count}, 线程数: {self.thread_count}, 间隔: {interval}秒")
        
        # 重置计数器和结果
        self.success_counter.set_value(0)
        self.total_counter.set_value(0)
        self.all_results.clear()
        
        # 计算每个线程的任务数量
        tasks_per_thread = total_count // self.thread_count
        remaining_tasks = total_count % self.thread_count
        
        thread_tasks = [tasks_per_thread] * self.thread_count
        for i in range(remaining_tasks):
            thread_tasks[i] += 1
        
        self.logger.log_info(f"任务分配: {thread_tasks}")
        
        # 启动线程池
        with ThreadPoolExecutor(max_workers=self.thread_count) as executor:
            # 提交任务
            futures = []
            for i in range(self.thread_count):
                if thread_tasks[i] > 0:
                    future = executor.submit(
                        self._worker_thread,
                        i + 1,
                        thread_tasks[i],
                        interval,
                        skip_night,
                        night_start,
                        night_end
                    )
                    futures.append(future)
            
            try:
                # 等待所有线程完成
                for future in as_completed(futures):
                    try:
                        thread_results = future.result()
                        with self.results_lock:
                            self.all_results.extend(thread_results)
                    except Exception as e:
                        self.logger.log_error("线程执行异常", e)
            
            except KeyboardInterrupt:
                self.logger.log_warning("收到中断信号，正在停止所有线程...")
                self.scheduler.stop()
                
                # 等待所有线程完成
                for future in futures:
                    try:
                        future.result(timeout=5)
                    except Exception:
                        pass
        
        # 收集剩余结果
        while not self.results_queue.empty():
            try:
                result = self.results_queue.get_nowait()
                if result not in self.all_results:
                    self.all_results.append(result)
            except queue.Empty:
                break
        
        success_count = self.success_counter.get_value()
        total_attempts = self.total_counter.get_value()
        
        self.logger.log_task_completed(success_count, total_attempts)
        return success_count, total_attempts, self.all_results
    
    def get_progress(self) -> Dict:
        """获取当前进度"""
        return {
            'success_count': self.success_counter.get_value(),
            'total_count': self.total_counter.get_value(),
            'thread_count': self.thread_count,
            'is_running': not self.scheduler.is_stopped(),
            'is_paused': not self.scheduler.pause_event.is_set()
        }
    
    def pause_all_threads(self):
        """暂停所有线程"""
        self.scheduler.pause()
    
    def resume_all_threads(self):
        """恢复所有线程"""
        self.scheduler.resume()
    
    def stop_all_threads(self):
        """停止所有线程"""
        self.scheduler.stop()
        # 清理所有注册核心的定时器
        if hasattr(self, 'registration_cores'):
            for core in self.registration_cores:
                try:
                    core.cleanup_phone_timers()
                except:
                    pass
