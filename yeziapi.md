椰子云api接口文档:

如果不能复制请更换浏览器或者下载文档查看：点击下载api文档
主域名:http://api.sqhyw.net:90
备用域名:http://api.xuce.top:90
注意：对服务器的所有请求及返回的请求，编码都为UTF-8 请解码后处理，请求方式为GET
1.用户注册接口 老有人输错接口 注意 后面是logins 不是login
2.返回的token虽然每次都会变，但是不修改密码 之前任意一次返回的token都可以一直使用,不用每次都获取
3.login是测试接口,返回的token是无效的
4.X是示例，具体参数请自行替换
5.返回的参数中 “1分钟内剩余取卡数” 必须处理在小于10时 停止请求,否则拉黑IP需要1个小时才释放
6.指定取卡时请填写专属的对接码【例：12585----xxxx】


Api支持功能如下：
1.登录     2.获取余额     3.取卡     4.获取短信    5.释放号码
6.拉黑号码     7.获取已对接专属     8.重新对接

-------------------------------------------------------------------------------------------------------------------
1.登录：
请求URL：
http://api.sqhyw.net:90/api/logins
请求示例主域名:http://api.sqhyw.net:90/api/logins?username=zzzxxx&password=xxxxx
备用域名:http://api.xuce.top:90/api/logins?username=zzzxxx&password=xxxxx
请求方式：GET

参数示例：
参数名必选类型说明username是string用户名password是string密码

返回示例:
{
"token": "mhLO3K8DPMg5L/kkXWBpnemaI6D8iU6Nlz+LciAbi8ZRzFgdxK1UYN4BGSR3w5O0dQM+SASLQVJmof5NJ8LtT4/+YoXpXDtnjpwMFirlGJwjlx3sMLPLaa1M5y",
"data": [{
"money": "300",
"money_1": "0.0000",
"id": "10000",
"leixing": "用户"
}]
}
返回参数说明：
参数名类型 说明token文本后续请求所需要的money文本余额id文本你的用户ID

----------------------------------------------------------------------------------------------------------------------------
2.用户获取余额:
请求URL：
http://api.sqhyw.net:90/api/get_myinfo
请求示例主域名:http://api.sqhyw.net:90/api/get_myinfo?token=xxxxxxx
备用域名:http://api.xuce.top:90/api/get_myinfo?token=xxxxxxx
请求方式：GET

参数示例：
参数名必选类型说明token是string登录返回的token

返回示例：
{
    "message": "ok",
    "data": [{
        "money": "179.6000",
        "money_1": "0.0000"
    }]
}

返回参数说明：
参数名类型说明moneyString余额

----------------------------------------------------------------------------------------------------------------------------
3.用户取卡接口:
请求URL：
http://api.sqhyw.net:90/api/get_mobile
普通取卡例子:http://api.sqhyw.net:90/api/get_mobile?token=你的token&project_id=项目ID
专属取卡例子:http://api.sqhyw.net:90/api/get_mobile?token=你的token&project_id=专属项目对接码
从账户所有专属随机取卡例子:http://api.sqhyw.net:90/api/get_mobile?token=你的token&project_id=项目ID&special=1
从普通项目和专属对接码指定取卡例子:http://api.sqhyw.net:90/api/get_mobile?token=你的token&project_id=项目ID&phone_num=要取的指定号码
从账户所有专属随机指定取卡例子:http://api.sqhyw.net:90/api/get_mobile?token=你的token&project_id=项目ID&special=1&phone_num=要取的指定号码
指定号段取卡例子:http://api.sqhyw.net:90/api/get_mobile?token=你的token&project_id=项目ID&scope=170(最多支持前5位)
请求方式：GET
参数示例：
参数名必选类型说明token是string登录返回的tokenproject_id是string项目ID;普通项目填普通项目的ID，专属类型也可以填写专属项目的对接码【例：12585----xxxx】special是string从专属取卡：special=1，不加这个参数取普通项目的卡 	注意：此参数只有项目id是普通项目的时候才可以loop否string是否过滤项目 1过滤 2不过滤 默认不过滤operator否string运营商 (0=默认 1=移动 2=联通 3=电信 4=实卡 5=虚卡) 可空phone_num否string指定取号的话 这里填要取的手机号scope否string指定号段 最多支持号码前5位. 例如可以为165，也可以为16511address否string归属地选择 例如 湖北 甘肃 不需要带省字api_id否string如果是开发者,此处填写你的用户ID才有收益，注意是用户ID不是登录账号scope_black否string排除号段最长支持7位且可以支持多个,最多支持20个号段。用逗号分隔 比如150,1511111,15522creat_time否string输入整数,单位/天,用来过滤上线时间的机器.比如输入7,那么获取到的手机号最少上线了7天，范围1-60

返回示例：
{
"message": "ok",
"mobile": "16532643928",
"data": [],
"1分钟内剩余取卡数": "298"}

返回参数说明：
参数名类型说明messageString结果提示mobileString手机号1分钟内剩余取卡数String剩余取卡数如果小于10时 停止请求,否则拉黑IP需要1个小时才释放

----------------------------------------------------------------------------------------------------------------------------
4.用户获取短信:
请求URL：
http://api.sqhyw.net:90/api/get_message
请求示例主域名:http://api.sqhyw.net:90/api/get_message?token=你的token&project_id=项目ID&phone_num=取卡返回的手机号
备用域名:http://api.xuce.top:90/api/get_message?token=你的token&project_id=项目ID&phone_num=取卡返回的手机号

请求方式：GET
参数示例：
参数名必选类型说明token是string登录返回的tokenproject_id是string项目ID;普通项目填普通项目的ID，专属类型也可以填写专属项目的对接码【例：12585----xxxx】special否string如果取卡时调用了此参数，这里必须要填 special=1，否则获取不到短信phone_num是stringget_mobile取卡接口返回的手机号
短信如果还没到返回实例,返回这个请继续请求：
{
    "message": "ok",
    "data": []
}
短信到达返回实例：
{
    "message": "ok",
    "code": "807272",
    "data": [{
        "project_id": "10079",
        "modle": "【酷狗音乐】您的登录验证码807272。如非本人操作，请不要把验证码泄露给任何人。",
        "phone": "16532645760",
        "project_type": "1"
    }]
}
返回参数说明：
参数名类型说明codeString验证码modleString短信完整内容project_idString项目IDproject_typeString项目类型

----------------------------------------------------------------------------------------------------------------------------
5.用户释放号码：
请求URL：
http://api.sqhyw.net:90/api/free_mobile
请求示例主域名:http://api.sqhyw.net:90/api/free_mobile
备用域名:http://api.xuce.top:90/api/free_mobile

取号后请等待至少200秒以上再释放，释放过早会因为信号等其他原因导致验证码延迟，而收不到短信，而且过早释放并不会释放取号数量!!!

请求方式：GET
参数示例：
参数名必选类型说明token是string登录返回的tokenproject_id否string普通项目填普通项目的ID，专属类型也可以填写专属项目的对接码【例：12585----xxxx】special否string如果取卡时调用了此参数，这里必须要填 special=1，否则不能释放号码phone_num否stringget_mobile取卡接口返回的手机号

返回示例：
 {
  "message": "ok",
    "data": []
}
返回参数说明：
参数名类型说明messagString返回结果,请求成功返回ok

备注：
释放所有号码:http://api.sqhyw.net:90/api/free_mobile?token=xxxxx;
释放指定号码:http://api.sqhyw.net:90/api/free_mobile?token=xxxxx&phone_num=xxxxx
释放号码的指定项目:http://api.sqhyw.net:90/api/free_mobile?token=xxxxx&phone_num=xxxxx&project_id=xxxx&project_type=X
-- X是示例，具体参数请自行替换


----------------------------------------------------------------------------------------------------------------------------
6.用户拉黑号码：
请求URL：
http://api.sqhyw.net:90/api/add_blacklist
请求示例主域名:http://api.sqhyw.net:90/api/add_blacklist?token=你的token&project_id=拉黑的项目ID&phone_num=拉黑的号码
备用域名:http://api.xuce.top:90/api/add_blacklist?token=你的token&project_id=拉黑的项目ID&phone_num=拉黑的号码
请求方式：GET
参数示例：
参数名必选类型说明token是string登录返回的tokenproject_id是string普通项目填普通项目的ID，专属类型也可以填写专属项目的对接码【例：12585----xxxx】special否string如果取卡时调用了此参数，这里必须要填 special=1，否则拉黑不了号码phone_num是stringget_mobile取卡接口返回的手机号

返回示例：
{
    "message": "ok",
    "data": []
}
返回参数说明：
参数名类型说明messageString返回结果,请求成功返回ok

----------------------------------------------------------------------------------------------------------------------------
7.获取已对接专属：
请求URL：
http://api.sqhyw.net:90/api/get_join
请求示例主域名:http://api.sqhyw.net:90/api/get_join
备用域名http://api.xuce.top:90/api/get_join
请求方式：GET
参数示例：
参数名必选类型说明token是string登录返回的token

返回示例：
{"message":"ok","data":[{"id":"2482069","user_id":"56495","project_id":"37600","price":"0.22","key_":"37600----E02IZ0","service_price":"0.20","state":"0","keyword":"比心","user_count":"37","name":"比心","old_price":"0.2200","已用":"4","在线":"550","卡类型":"实卡"},{"id":"1865795","user_id":"212266","project_id":"10699","price":"4.40","key_":"10699----5419W7","service_price":"4.00","state":"0","keyword":"酷狗直播","user_count":"1","name":"酷狗直播","old_price":"4.4000","已用":"0","在线":"63","卡类型":"实卡"},{"id":"2525085","user_id":"27373","project_id":"10699","price":"0.60","key_":"10699----EX6SHY","service_price":"0.55","state":"0","keyword":"酷狗直播","user_count":"17","name":"酷狗直播","old_price":"0.6000","已用":"231","在线":"1357","卡类型":"实卡"},{"id":"3362925","user_id":"2","project_id":"98289","price":"0.33","key_":"98289----8Z29DA","service_price":"0.30","state":"0","keyword":"正弘物业","user_count":"1","name":"正弘物业","old_price":"0.3300","已用":"0","在线":"107","卡类型":"混合号段"},{"id":"4790588","user_id":"314109","project_id":"10649","price":"0.13","key_":"10649----6DD292","service_price":"0.12","state":"0","keyword":"一鸣食品","user_count":"0","name":"一鸣食品","old_price":"0.1300","已用":"115","在线":"1379","卡类型":"实卡"},{"id":"3671974","user_id":"241297","project_id":"10079","price":"0.16","key_":"10079----SG577E","service_price":"0.15","state":"0","keyword":"酷狗音乐","user_count":"11","name":"酷狗音乐","old_price":"0.1600","已用":"5","在线":"206","卡类型":"虚卡"},{"id":"4877676","user_id":"314109","project_id":"25486","price":"0.44","key_":"25486----0H048C","service_price":"0.40","state":"0","keyword":"初心互动","user_count":"20","name":"初心互动","old_price":"0.4400","已用":"1087","在线":"1379","卡类型":"实卡"},{"id":"4719047","user_id":"314109","project_id":"10404","price":"1.87","key_":"10404----7QLJKX","service_price":"1.70","state":"0","keyword":"虎牙科技","user_count":"17","name":"虎牙科技","old_price":"1.8700","已用":"90","在线":"1379","卡类型":"实卡"}]}

返回参数说明：
参数名类型说明idString专属项目IDkey_String专属对接码priceString专属的价格old_priceString你对接时专属的价格,如果old_price不等于 price ,说明专属需要重新对接user_IdString卡商的ID

----------------------------------------------------------------------------------------------------------------------------
8.重新对接：
请求URL：
http://api.sqhyw.net:90/api/sub_join
请求示例主域名:http://api.sqhyw.net:90/api/sub_join
备用域名:http://api.xuce.top:90/api/sub_join
请求方式：GET
参数示例：
参数名必选类型说明token是string登录返回的tokenkey_是string需要重新对接的专属对接码 或是专属ID

返回示例：
{
    "message": "ok",
    "data": []
}

返回参数说明：
参数名类型说明messageString返回结果,请求成功返回ok

重新对接: http://api.sqhyw.net:90/api/sub_join?token=xxxxx&key_=专属对接码
X是示例，具体参数请自行替换

账户：jiushan93
密码：y123456abc
项目id：946229