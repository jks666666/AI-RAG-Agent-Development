import requests
import os
import time

def is_online():
    return os.system("ping -n 1 8.8.8.8 >nul") == 0

def login():
    url = "https://login.csust.edu.cn:802/eportal/portal/login"

    params = {
        "callback": "dr1003",
        "login_method": "1",
        "user_account": ",0,19040584955",
        "user_password": "Aa123456",
        "wlan_user_ip": "10.161.168.152",
        "wlan_user_ipv6": "",
        "wlan_user_mac": "",
        "wlan_ac_ip": "192.168.130.254",
        "wlan_ac_name": "ME60-X8-1",
        "jsVersion": "4.2.1",
        "terminal_type": "1",
        "lang": "zh-cn",
        "v": "1015"
    }

    try:
        res = requests.get(url, params=params, timeout=10)
        print("登录返回：", res.text)
    except Exception as e:
        print("登录失败:", e)

while True:
    if not is_online():
        print("掉线，尝试登录...")
        login()
    time.sleep(60)