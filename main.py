import requests
from bs4 import BeautifulSoup
import base64
from urllib.parse import quote
import re

class PE():
    def __init__(self):
        self.username = "你的学号"
        self.password = "你的密码"
        self.name = "你的姓名"
        self.session = requests.Session()

    def encrypt(self,pwd):
        step1 = base64.b64encode(pwd.encode('utf-8')).decode('utf-8')
        return step1

    def get_lt(self):
        lt_url = "http://sso.cczu.edu.cn/sso/login?service=http%3a%2f%2fjwxk.cczu.edu.cn%2floginN.aspx"
        lt_resp = self.session.get(lt_url)
        lt_status_code = lt_resp.status_code
        if lt_status_code == 200:
            html = lt_resp.text
            soup = BeautifulSoup(html, 'html.parser')
            div = soup.find('div',class_ = "form-actions mobile-padding")
            lt_value = div.find('input', {'name': 'lt'})['value']
            execution_value = div.find('input', {'name': 'execution'})['value']
            eventId_value = div.find('input', {'name': '_eventId'})['value']
        else:
            print(lt_status_code)
        self.get_ticket(lt_value,execution_value,eventId_value)

    def get_ticket(self,lt_value,execution_value,eventId_value):
        ticket_url = "http://sso.cczu.edu.cn/sso/login?service=http%3a%2f%2fjwxk.cczu.edu.cn%2floginN.aspx"
        # 学到了 看content-type，假如为application/x-www-form-urlencoded则是data，假如为application/json则是json
        ticket_data = {
            "username": self.username,
            "password":self.encrypt(self.password),
            "lt" : lt_value,
            "execution" : execution_value,
            "_eventId" : eventId_value
        }
        JSESSIONID = self.session.cookies.get_dict()['JSESSIONID']
        ticket_headers = {
            "Host": "sso.cczu.edu.cn",
            "Connection": "keep-alive",
            "Content-Length": "144",
            "Cache-Control": "max-age=0",
            "Upgrade-Insecure-Requests": "1",
            "Origin": "http://sso.cczu.edu.cn",
            "User-Agent": "Mozilla / 5.0(Windows NT 10.0;Win64;x64) AppleWebKit / 537.36(KHTML, likeGecko) Chrome / 151.0.0.0Safari / 537.36",
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": "http://sso.cczu.edu.cn/sso/login?service=http%3a%2f%2fjwxk.cczu.edu.cn%2floginN.aspx",
            "Cookie":f"JSESSIONID={JSESSIONID}; enter_login_url=http%3A%2F%2Fsso.cczu.edu.cn%2Fsso%2Flogin%3Fservice%3Dhttp%253a%252f%252fjwxk.cczu.edu.cn%252floginN.aspx"
        }
        ticket_resp = self.session.post(ticket_url, data=ticket_data,headers = ticket_headers,allow_redirects=False)
        ticket_status_code = ticket_resp.status_code
        if ticket_status_code == 302:
            print(ticket_resp.text)
            location = ticket_resp.headers.get('Location')
        else:
            print(ticket_status_code)
        self.login(location)

    def login(self,location):
        login_url = location
        login_headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Encoding": "gzip, deflate",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Cache-Control": "max-age=0",
            "Host": "jwxk.cczu.edu.cn",
            "Proxy-Connection": "keep-alive",
            "Referer": "http://sso.cczu.edu.cn/",
            "Upgrade-Insecure-Requests": "1",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
        }
        login_resp = self.session.get(login_url,headers=login_headers,allow_redirects=False)
        login_status_code = login_resp.status_code

    def check_class(self):
        class_url = "http://jwxk.cczu.edu.cn/web_xsxk/ty_xsxk_xh_sql_new.aspx?dm=0003-008"
        class_headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Proxy-Connection': 'keep-alive',
            'Referer': 'http://jwxk.cczu.edu.cn/View/indexTablejw.aspx',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36',
        }
        class_resp = self.session.get(class_url,headers=class_headers)
        class_status_code = class_resp.status_code
        if class_status_code == 200:
            html = class_resp.text
            soup = BeautifulSoup(html, 'html.parser')
            inputs = soup.find_all('input',value="选 课")
            print("="*50)
            for index,content in enumerate(inputs):
                # 起名采用了cczu教务系统的习惯
                current_td = input.find_parent('td')
                next_tds = current_td.find_all_next('td')
                kcbh = next_tds[1].text.strip()
                xmmc = next_tds[2].text.strip()
                js = next_tds[3].text.strip()
                kxrs = next_tds[5].text.strip()
                if index == 0:
                    initial_num = int(kcbh)
                print(f"课程编号：{kcbh}")
                print(f"项目名称：{xmmc}")
                print(f"教师：{js}")
                print(f"可选人数：{kxrs}")
                print("="*50)

        else:
            print(class_status_code)
        num = input("请输入你想选择的课程的课程编码：")
        target = int(num) - initial_num
        self.pick(target,soup)

    # ASP.NET 选课系统中的链式操作
    def pick(self,target,soup):
        pick_url = "http://jwxk.cczu.edu.cn/web_xsxk/ty_xsxk_xh_sql_new.aspx?dm=0003-008"
        VIEWSTATE0 = soup.find('input',id="__VIEWSTATE")
        pick_data={
            "ScriptManager1":"UpdatePanel2|GVgxkbk",
            "__EVENTARGUMENT":f"Select${target}",
            "Txtxsxx":f"{self.username}  {self.name}",
            "TextBox1":"1",
            "__EVENTTARGET":"GVgxkbk",
            "__VIEWSTATEGENERATOR":"D3EBF925",
            "__ASYNCPOST":"true",
            "__VIEWSTATEENCRYPTED":"",
            "__VIEWSTATE":f"{VIEWSTATE0}"
        }
        resp0 = self.session.post(pick_url,data=pick_data)
        pattern = r'__VIEWSTATE\|([^|]+)'
        VIEWSTATE_STRING = re.match(pattern,resp0.text)
        FINAL_VIEWSTATE = VIEWSTATE_STRING.group(1)
        pick_data = {
            "ScriptManager1": "UpdatePanel2|GVgxkbk",
            "__EVENTARGUMENT": f"Select${target}",
            "Txtxsxx": f"{self.username}  {self.name}",
            "TextBox1": "1",
            "__EVENTTARGET": "GVgxkbk",
            "__VIEWSTATEGENERATOR": "D3EBF925",
            "__ASYNCPOST": "true",
            "__VIEWSTATEENCRYPTED": "",
            "__VIEWSTATE": f"{FINAL_VIEWSTATE}"
        }
        pick_resp = self.session.post(pick_url,data=pick_data)


if __name__ == "__main__":
    pe = PE()
    pe.get_lt()
    pe.check_class()