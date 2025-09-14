# -*- coding: utf-8 -*-
"""
Thingo自动注册脚本配置文件
包含所有必要的配置参数
"""

# ==================== 接码平台选择配置 ====================
# 默认使用的接码平台 ('haozhuma' 或 'yezi')
DEFAULT_SMS_PLATFORM = "haozhuma"

# 是否启用平台自动切换
ENABLE_PLATFORM_SWITCHING = True

# ==================== 好助码平台配置 ====================
# API账号和密码
API_USER = "2fab7e28b98c92ce0d38f4e778a40d279428675c5deb53b0"
API_PASS = "2f38e73b8918a519a7588b5e694449a21ce97228de5ec5245921060810d0571c"

# 服务器地址配置（可选择最佳线路）
API_SERVERS = [
    "https://api.haozhuma.com",
    "https://api.haozhuyun.com"
]

# 项目ID（接码平台的项目标识）
PROJECT_ID = "102558"  # 请根据实际项目ID修改

# ==================== Thingo注册配置 ====================
# 注册推荐人ID（注册请求时的参数）
INVITE_USER_ID = "395B0ECBCC9E413DB68954DF47B33F44"

# ==================== 号码筛选配置 ====================
# 号码省份（参考API文档省份代码表）
# 44=广东, 31=上海, 11=北京, 32=江苏, 33=浙江
PROVINCE = ""  # 留空为不限制省份

# 指定号段（多个号段用|分隔，如：1380|1580|1880）
PARAGRAPH = ""  # 留空为不限制号段

# 排除号段（多个号段用|分隔）
EXCLUDE = "19"  # 留空为不排除任何号段

# 号码类型（留空为不限制，1=只取虚拟，2=只取实卡）
ASCRIPTION = "1"  # 留空为不限制

# 运营商类型（1=移动，5=联通，9=电信，14=广电，16=虚拟运营商）
ISP = ""  # 留空为不限制运营商

# ==================== 开发者配置 ====================
# 开发者账号（用于获取消费分成）
AUTHOR = "jiushan93"  # 开发者账号

# ==================== 任务配置 ====================
# 任务数量（成功注册数量达到该值则停止注册）
TASK_COUNT = 10

# 注册频率（多少秒注册一个）
REGISTER_INTERVAL = 30

# 跳过夜晚时段（在北京时间23:00到9:00这个时段不注册）
SKIP_NIGHT = True

# 夜晚时段开始时间（小时，24小时制）
NIGHT_START_HOUR = 23

# 夜晚时段结束时间（小时，24小时制）
NIGHT_END_HOUR = 9

# 线程数（最小1，最大6）
THREAD_COUNT = 1

# ==================== 超时配置 ====================
# 获取验证码超时时间（秒）
SMS_TIMEOUT = 120

# 获取验证码请求间隔（秒）
SMS_CHECK_INTERVAL = 5

# HTTP请求超时时间（秒）
HTTP_TIMEOUT = 30

# 号码释放拉黑延迟时间（秒）- 获取号码后多长时间释放拉黑
PHONE_RELEASE_DELAY = 200

# ==================== 多手机号并行注册配置 ====================
# 是否启用多手机号并行注册
ENABLE_MULTI_PHONE_REGISTRATION = True

# 并行获取的手机号数量 (好助码平台建议2-3个，椰子云平台可以更多)
PARALLEL_PHONE_COUNT = 3

# 验证码轮询配置
SMS_POLL_MAX_ATTEMPTS = 30  # 最大轮询次数
SMS_POLL_INTERVAL = 2       # 轮询间隔（秒）
SMS_POLL_TIMEOUT = 100      # 单组号码轮询超时时间（秒）
USE_FIRST_CODE_IMMEDIATELY = False  # 是否立即使用第一个验证码（True=立即使用，False=等待轮询时间结束）

# ==================== 日志配置 ====================
# 日志文件路径
LOG_DIR = "logs"

# 日志文件名格式
LOG_FILE_FORMAT = "register_%Y%m%d.log"

# 日志级别（DEBUG, INFO, WARNING, ERROR, CRITICAL）
LOG_LEVEL = "INFO"

# 控制台日志级别
CONSOLE_LOG_LEVEL = "INFO"

# 日志格式
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"

# 日期格式
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ==================== Thingo API配置 ====================
# Thingo基础URL
THINGO_BASE_URL = "https://www.thingo.com.cn"

# 发送验证码API
SEND_SMS_API = "/intelligentAgentPlatform-identity/api/engine/flow"

# 验证验证码API
VERIFY_SMS_API = "/intelligentAgentPlatform-identity/api/engine/flow"

# 用户注册API
REGISTER_API = "/intelligentAgentPlatform-identity/api/engine/flow"

# 请求头配置
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4621.0 Safari/537.36",
    "Origin": "https://www.thingo.com.cn",
    "Referer": "https://www.thingo.com.cn/",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "sec-ch-ua": '"Chromium";v="21", " Not;A Brand";v="99"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty"
}

# ==================== 流程ID配置 ====================
# 发送短信验证码流程ID
SEND_SMS_FLOW_ID = "@cn.com.thingo.intelligentAgentPlatform.identity/FLOW_SEND_S_M_S_VERIFICATION_CODE"

# 验证短信验证码流程ID
VERIFY_SMS_FLOW_ID = "@cn.com.thingo.intelligentAgentPlatform.identity/FLOW_VERIFY_S_M_S_VERIFICATION_CODE"

# 新用户注册登录流程ID
REGISTER_FLOW_ID = "@cn.com.thingo.intelligentAgentPlatform.identity/FLOW_NEW_USER_REGISTRATION_AND_LOGIN"

# ==================== 重试配置 ====================
# 最大重试次数
MAX_RETRY_COUNT = 3

# 重试间隔（秒）
RETRY_INTERVAL = 5

# ==================== 余额检查配置 ====================
# 最低余额警告阈值
MIN_BALANCE_WARNING = 5.0

# 最低余额停止阈值
MIN_BALANCE_STOP = 1.0

# ==================== 平台切换配置 ====================
# 单个服务器最大失败次数（超过后切换服务器）
MAX_SERVER_FAILURES = 3

# 单个平台最大失败次数（超过后切换平台）
MAX_PLATFORM_FAILURES = 6

# 失败计数重置时间（秒）
FAILURE_RESET_TIME = 300

# 平台切换冷却时间（秒）
PLATFORM_SWITCH_COOLDOWN = 60
