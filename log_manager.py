# -*- coding: utf-8 -*-
"""
日志管理模块
提供注册日志的查看、统计和管理功能
"""

import os
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from collections import defaultdict
from config import LOG_DIR


class RegistrationRecord:
    """注册记录类"""
    
    def __init__(self, timestamp: str, phone: str, location: str, 
                 status: str, error_reason: str = ""):
        self.timestamp = timestamp
        self.phone = phone
        self.location = location
        self.status = status  # 'success' 或 'failed'
        self.error_reason = error_reason
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'timestamp': self.timestamp,
            'phone': self.phone,
            'location': self.location,
            'status': self.status,
            'error_reason': self.error_reason
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'RegistrationRecord':
        """从字典创建实例"""
        return cls(
            timestamp=data['timestamp'],
            phone=data['phone'],
            location=data['location'],
            status=data['status'],
            error_reason=data.get('error_reason', '')
        )


class LogManager:
    """日志管理器"""
    
    def __init__(self):
        self.log_dir = LOG_DIR
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
    
    def _get_log_files(self) -> List[str]:
        """获取所有日志文件"""
        log_files = []
        if os.path.exists(self.log_dir):
            for filename in os.listdir(self.log_dir):
                if filename.startswith('register_') and filename.endswith('.log'):
                    log_files.append(filename)
        return sorted(log_files, reverse=True)  # 按日期倒序
    
    def _parse_log_line(self, line: str) -> Optional[RegistrationRecord]:
        """解析日志行"""
        try:
            # 匹配时间戳
            timestamp_match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
            if not timestamp_match:
                return None
            
            timestamp = timestamp_match.group(1)
            
            # 解析注册成功的日志
            success_pattern = r'注册成功 - 手机号: (\d+), 归属地: (.+)'
            success_match = re.search(success_pattern, line)
            if success_match:
                phone = success_match.group(1)
                location = success_match.group(2)
                return RegistrationRecord(timestamp, phone, location, 'success')
            
            # 解析注册失败的日志
            failed_pattern = r'注册失败 - 手机号: (\d+), 归属地: (.+?), 错误: (.+)'
            failed_match = re.search(failed_pattern, line)
            if failed_match:
                phone = failed_match.group(1)
                location = failed_match.group(2)
                error_reason = failed_match.group(3)
                return RegistrationRecord(timestamp, phone, location, 'failed', error_reason)
            
            return None
            
        except Exception:
            return None
    
    def _get_date_from_filename(self, filename: str) -> Optional[str]:
        """从文件名提取日期"""
        match = re.search(r'register_(\d{8})\.log', filename)
        if match:
            date_str = match.group(1)
            # 转换为 YYYY-MM-DD 格式
            return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
        return None
    
    def get_daily_summary(self) -> Dict[str, Dict]:
        """获取每日注册统计摘要"""
        summary = defaultdict(lambda: {'success': 0, 'failed': 0, 'total': 0})
        
        log_files = self._get_log_files()
        
        for filename in log_files:
            date = self._get_date_from_filename(filename)
            if not date:
                continue
            
            filepath = os.path.join(self.log_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        record = self._parse_log_line(line)
                        if record:
                            if record.status == 'success':
                                summary[date]['success'] += 1
                            else:
                                summary[date]['failed'] += 1
                            summary[date]['total'] += 1
            except Exception as e:
                print(f"读取日志文件失败: {filename}, 错误: {e}")
        
        return dict(summary)
    
    def get_daily_records(self, date: str) -> List[RegistrationRecord]:
        """获取指定日期的详细注册记录"""
        records = []
        
        # 将日期转换为文件名格式
        try:
            date_obj = datetime.strptime(date, '%Y-%m-%d')
            filename = f"register_{date_obj.strftime('%Y%m%d')}.log"
            filepath = os.path.join(self.log_dir, filename)
            
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    for line in f:
                        record = self._parse_log_line(line)
                        if record:
                            records.append(record)
        except Exception as e:
            print(f"读取日期 {date} 的日志失败: {e}")
        
        return records
    
    def get_recent_records(self, days: int = 7) -> List[RegistrationRecord]:
        """获取最近几天的注册记录"""
        records = []
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            daily_records = self.get_daily_records(date_str)
            records.extend(daily_records)
            current_date += timedelta(days=1)
        
        # 按时间倒序排列
        records.sort(key=lambda x: x.timestamp, reverse=True)
        return records
    
    def get_statistics(self, days: int = 30) -> Dict:
        """获取统计信息"""
        summary = self.get_daily_summary()
        
        # 计算指定天数内的统计
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        total_success = 0
        total_failed = 0
        total_attempts = 0
        
        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            if date_str in summary:
                total_success += summary[date_str]['success']
                total_failed += summary[date_str]['failed']
                total_attempts += summary[date_str]['total']
            current_date += timedelta(days=1)
        
        success_rate = (total_success / total_attempts * 100) if total_attempts > 0 else 0
        
        return {
            'period_days': days,
            'total_attempts': total_attempts,
            'total_success': total_success,
            'total_failed': total_failed,
            'success_rate': round(success_rate, 2)
        }
    
    def export_records_to_json(self, date: str, output_file: str = None) -> str:
        """导出指定日期的记录到JSON文件"""
        records = self.get_daily_records(date)
        
        if output_file is None:
            output_file = f"register_records_{date.replace('-', '')}.json"
        
        data = {
            'date': date,
            'total_records': len(records),
            'records': [record.to_dict() for record in records]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return output_file
    
    def search_records_by_phone(self, phone: str, days: int = 30) -> List[RegistrationRecord]:
        """根据手机号搜索记录"""
        records = self.get_recent_records(days)
        return [record for record in records if phone in record.phone]
    
    def get_error_analysis(self, days: int = 7) -> Dict[str, int]:
        """获取错误原因分析"""
        records = self.get_recent_records(days)
        error_count = defaultdict(int)
        
        for record in records:
            if record.status == 'failed' and record.error_reason:
                error_count[record.error_reason] += 1
        
        return dict(error_count)
