# -*- coding: utf-8 -*-
"""
椰子云接码平台配置文件
"""

# ==================== 椰子云接码平台配置 ====================
# API账号和密码
YEZI_API_USER = "jiushan93"
YEZI_API_PASS = "y123456abc"

# 服务器地址配置（主域名和备用域名）
YEZI_API_SERVERS = [
    "http://api.sqhyw.net:90",
    "http://api.xuce.top:90"
]

# 项目ID
YEZI_PROJECT_ID = "946229"

# ==================== 椰子云号码筛选配置 ====================
# 运营商类型（0=默认，1=移动，2=联通，3=电信，4=实卡，5=虚卡）
YEZI_OPERATOR = "5"  # 留空为不限制运营商

# 指定号段（最多支持前5位，如：165、16511）
YEZI_SCOPE = ""  # 留空为不限制号段

# 排除号段（最长支持7位，多个用逗号分隔，如：150,1511111,15522）
YEZI_SCOPE_BLACK = "19,16"  # 留空为不排除任何号段

# 归属地选择（如：湖北、甘肃，不需要带省字）
YEZI_ADDRESS = ""  # 留空为不限制归属地

# 是否过滤项目（1=过滤，2=不过滤，默认不过滤）
YEZI_LOOP = ""  # 留空为默认

# 专属取卡（1=从专属取卡，不加这个参数取普通项目的卡）
YEZI_SPECIAL = ""  # 留空为普通项目

# 指定取号（填要取的手机号）
YEZI_PHONE_NUM = ""  # 留空为随机取号

# 过滤上线时间（整数，单位/天，范围1-60）
YEZI_CREATE_TIME = ""  # 留空为不过滤

# 开发者ID（如果是开发者，填写用户ID才有收益）
YEZI_API_ID = ""  # 留空为无收益

# ==================== 椰子云超时配置 ====================
# HTTP请求超时时间（秒）
YEZI_HTTP_TIMEOUT = 30

# 最大重试次数
YEZI_MAX_RETRY_COUNT = 3

# 重试间隔时间（秒）
YEZI_RETRY_INTERVAL = 2

# 最低余额警告阈值
YEZI_MIN_BALANCE_WARNING = 10.0

# 最低余额停止阈值
YEZI_MIN_BALANCE_STOP = 1.0

# ==================== 椰子云特殊配置 ====================
# 1分钟内剩余取卡数最小值（小于此值时停止请求，避免IP被拉黑）
YEZI_MIN_REMAINING_COUNT = 10

# 取号后释放的最小等待时间（秒）
YEZI_MIN_RELEASE_WAIT = 200

# ==================== 平台切换配置 ====================
# 单个服务器最大失败次数（超过后切换服务器）
MAX_SERVER_FAILURES = 3

# 单个平台最大失败次数（超过后切换平台）
MAX_PLATFORM_FAILURES = 6

# 失败计数重置时间（秒）
FAILURE_RESET_TIME = 300
