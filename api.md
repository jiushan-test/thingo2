api账号：2fab7e28b98c92ce0d38f4e778a40d279428675c5deb53b0
api密码：2f38e73b8918a519a7588b5e694449a21ce97228de5ec5245921060810d0571c

服务器地址（2024-11-16）
服务器地址
各位定制脚本/软件的开发者朋友，如果您是给客户定制的脚本/软件
请提供一个输入框以供客户填写服务器地址， 以便后续我们服务器地址发生改变时不受影响的持续获得收入
请自行测试哪个线路对于自己当地连通性比较好并随时更换好用的线路
请求协议	线路地址	备注	更新时间
HTTPS	api.haozhuma.com	-	2025-01-01
HTTPS	api.haozhuyun.com	-	2025-01-01
登录（用于获得token令牌）
1. 登录
更新时间：2022年10月12日 20时30分20秒

用于获取令牌

不要每一次获取号码都访问一次此接口，获得令牌后，后续就不要再次请求
请求URL

https://服务器地址/sms/?api=login&user=用户名&pass=密码
请求方式

GET/POST
参数

参数名	必选	类型	说明
user	是	string	用户名
pass	是	string	密码
返回成功示例

{
    "msg": "success",
    "code": 0,
    "token": "2f05a475cc82f05a4cc82f05a475cc8"
}
返回参数说明

参数名	说明
code	状态码，code=0为成功，code=-1为失败
msg	中文描述
token	令牌
备注

code=0或200为成功，code=-1为失败
令牌为固定值,除用户修改密码,否则不会变，开发者在写软件的时候登录只请求一次获取到令牌后即可！

获取本账号信息
1. 获取本账号信息
更新时间：2022年10月12日 20时30分20秒

用于账户余额、最大区号数量个人账户信息

请求URL

https://服务器地址/sms/?api=getSummary&token=令牌
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
返回成功示例

{
    "msg": "success",
    "code": 0,
    "money": "36.00",
    "num": 50
}
返回参数说明

参数名	说明
code	状态码，code=0，code=其他为失败
msg	中文描述
money	账户余额
num	最大区号数量
备注

code=0，code=其他为失败
令牌为固定值,除用户修改密码,否则不会变，开发者在写软件的时候登录只请求一次获取到令牌后即可！

获取号码（06-29）
1. 获取手机号
更新时间：2023年06月29日 00时30分20秒
更新内容：加入了uid参数，用于只取该对接码，加入多个对接码时可以用该参数只取这个对接码的手机号
请求URL
https://服务器地址/sms/?api=getPhone&token=用户令牌&sid=项目ID
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
sid	是	int	项目ID
isp	否	int	运营商，isp=1代表中国移动，参考运营商参数代码表
Province	否	string	号码省份，Province=44代表广东，参考省份代码表
ascription	否	int	号码类型，留空为不限制，ascription=1只取虚拟，ascription=2只取实卡
paragraph	否	int	只取号段，留空为不限制
exclude	否	int	排除号段，留空为不限制
uid	否	string	只取该对接码，加入多个对接码时可以用该参数只取这个对接码的手机号
author	否	string	开发者账号（置入该参数获取消费分成）开发者分成50%
备注
只取号段和排除号段 这两个参数多选的话可以使用 | 符号连接，如 1380|1580|1880

返回成功示例

{
    "code": "0",
    "msg": "成功",
    "sid": "1000",
    "shop_name": "淘宝网",
    "country_name": "cn",
    "country_code": "cn",
    "country_qu": "+86",
    "uid": null,
    "phone": "手机号",
    "sp": "移动",
    "phone_gsd": "广东"
}
返回参数说明

参数名	说明
code	状态码，code=0，code=其他为失败
msg	描述
sid	项目ID
country_name	国家名称
country_code	国家代码
country_qu	国家区号
uid	手机号所属对接码
phone	号码
sp	号码运营商
phone_gsd	号码归属地
备注

code=0，code=其他为失败

指定号码
1. 指定手机号
更新时间：2022年10月12日 20时30分20秒
此接口使用场景，当某个号码需要再次接吗，需要调用该接口进行占用，然后请求读取短信接口
请求URL

https://服务器地址/sms/?api=getPhone&token=用户令牌&sid=项目ID&phone=号码
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
sid	是	int	项目ID
phone	是	int	号码
author	否	string	开发者账号（置入该参数获取消费分成）
返回成功示例

{
    "code": "0",
    "msg": "成功",
    "sid": "22563",
    "country_name": "中国",
    "country_code": "cn",
    "country_qu": "+86",
    "phone": "132548966",
    "sp": "联通",
    "phone_gsd": "上海 上海"
}
返回参数说明

参数名	说明
code	状态码，code=0，code=其他为失败
msg	描述
sid	项目ID
country_name	国家名称
country_code	国家代码
country_qu	国家区号
phone	号码
sp	号码运营商
phone_gsd	号码归属地
备注

code=0，code=其他为失败

获取验证码
获取验证码
更新时间：2022年10月12日 20时30分20秒
请求URL

https://服务器地址/sms/?api=getMessage&token=用户令牌&sid=项目ID&phone=号码
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
sid	是	int	项目ID
phone	是	int	号码
返回成功示例

{
    "code": "0",
    "msg": "成功",
    "sms": "【游戏】您正在申请手机注册，验证码为：5184，1440分钟内有效！",
    "yzm": "123456"
}
返回参数说明

参数名	说明
code	状态码，code=0，code=其他为失败
msg	描述
sms	完整短信内容
yzm	系统识别的数字验证码
备注

code=0，code=其他为失败

释放号码
1. 释放指定手机号
不来码或者号码是老号可以调用此接口进行释放，但是下次获取号码还会出来，如果不想号码在分配给你请调用拉黑接口
请求URL

https://服务器地址/sms/?api=cancelRecv&token=用户令牌&sid=项目ID&phone=号码
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
sid	是	int	项目ID
phone	是	int	号码
返回成功示例

{
    "code": "0",
    "data": "null",
    "msg": "释放成功"
}
返回参数说明

参数名	说明
code	状态码，code=0为成功，code=-1为失败
data	-
msg	描述
备注

code=0或200为成功，code=-1为失败
2. 释放全部手机号
释放全部手机号
请求URL

http://服务器地址/sms/?api=cancelAllRecv&token=用户令牌
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
返回成功示例

{
    "code": "200",
    "data": "null",
    "msg": "success"
}
返回参数说明

参数名	说明
code	状态码，code=0，code=其他为失败
data	-
msg	描述
备注

code=0，code=其他为失败

拉黑号码
1. 拉黑指定手机号
如果这个号码你检测知道他不符合你的使用要求或是不来码，你不想这个号码再分配出来给你，请调用本接口拉黑
请求URL

https://服务器地址/sms/?api=addBlacklist&token=用户令牌&sid=项目ID&phone=号码
请求方式

GET/POST
参数

参数名	必选	类型	说明
token	是	string	令牌
sid	是	int	项目ID
phone	是	int	号码
返回成功示例

{
    "code": "0",
    "data": "null",
    "msg": "success"
}
返回参数说明

参数名	说明
code	状态码，code=0，code=其他为失败
data	-
msg	描述
备注

code=0，code=其他为失败

运营商参数代码表（2024-10-25）
运营商参数代表表
更新时间：2024年06月01日
省份	isp参数值	更新时间
中国移动	1	可用
中国移动/数据上网卡	2	-
中国移动/物联网卡	3	-
中国移动/虚拟运营商	4	-
中国联通	5	可用
中国联通/数据上网卡	6	-
中国联通/物联网卡	7	-
中国联通/虚拟运营商	8	-
中国电信	9	可用
中国电信/卫星电话卡	10	-
中国电信/数据上网卡/物联网卡	11	-
中国电信/物联网卡	12	-
中国电信/虚拟运营商	13	-
中国广电	14	可用
应急通信/卫星电话卡	15	-
虚拟运营商	16	可用 更新2024.10.25

省份代码表（2022-11-26）
省份代码参数表
更新时间：2022年11月26日 20时30分20秒
省份	代码
北京	11
天津	12
河北	13
山西	14
内蒙古	15
辽宁	21
吉林	22
黑龙江	23
上海	31
江苏	32
浙江	33
安徽	34
福建	35
江西	36
山东	37
河南	41
湖北	42
湖南	43
广东	44
广西	45
海南	46
重庆	50
四川	51
贵州	52
云南	53
西藏	54
陕西	61
甘肃	62
青海	63
宁夏	64
新疆	65