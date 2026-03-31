import requests
from bs4 import BeautifulSoup

class JiraAuth:
    def __init__(self, url, username, password):
        self.url = url
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "Mozilla/5.0"})
        # 禁用gzip压缩以避免解码错误
        self.session.headers.update({"Accept-Encoding": "identity"})
        # 设置超时时间为60秒
        self.timeout = 60
    
    def login(self):
        """登录JIRA并返回session"""
        try:
            # 1. 访问登录页面，获取cookie和token
            login_page = self.session.get(f"{self.url}/", timeout=self.timeout)
            
            # 2. 解析登录页面，获取必要的参数
            soup = BeautifulSoup(login_page.text, 'html.parser')
            
            # 查找登录表单
            login_form = soup.find('form', {'id': 'login-form'})
            if not login_form:
                print("无法找到登录表单")
                return False
            
            # 获取表单action
            action = login_form.get('action')
            if not action.startswith('http'):
                action = f"{self.url}{action}"
            
            # 提取atl_token
            atl_token = soup.find('meta', {'name': 'atlassian-token'})
            token_value = atl_token.get('content') if atl_token else ''
            
            # 准备登录数据
            login_data = {
                'os_username': self.username,
                'os_password': self.password,
                'os_cookie': 'true',
                'atl_token': token_value,
                'login': '登录'
            }
            
            # 3. 提交登录表单
            response = self.session.post(action, data=login_data, timeout=self.timeout)
            
            # 4. 检查登录是否成功
            if "Dashboard" in response.text or "我的仪表板" in response.text or response.status_code == 302:
                print("认证成功！")
                return True
            else:
                print("登录失败，可能是用户名或密码错误")
                return False
                
        except Exception as e:
            print(f"发生错误: {str(e)}")
            return False
    
    def get_projects(self):
        """获取项目列表"""
        try:
            response = self.session.get(f"{self.url}/rest/api/2/project", timeout=self.timeout)
            if response.status_code == 200:
                projects = response.json()
                print(f"API访问成功！找到 {len(projects)} 个项目")
                for project in projects:
                    print(f"- {project['name']} ({project['key']})")
                return projects
            else:
                print(f"API访问失败，状态码: {response.status_code}")
                return []
        except Exception as e:
            print(f"发生错误: {str(e)}")
            return []
    
    def get_issues(self, jql):
        """根据JQL查询获取问题"""
        try:
            # JIRA 6.0.5的API路径
            url = f"{self.url}/rest/api/2/search"
            params = {
                'jql': jql,
                'maxResults': 1000,  # 最多返回1000条
                'fields': '*all'  # 获取所有字段
            }
            
            response = self.session.get(url, params=params, timeout=self.timeout)
            
            if response.status_code == 200:
                data = response.json()
                issues = data.get('issues', [])
                print(f"API访问成功！找到 {len(issues)} 个问题")
                
                # 打印问题信息
                for issue in issues:
                    key = issue['key']
                    fields = issue['fields']
                    
                    print(f"\n{'='*80}")
                    print(f"问题: {key}")
                    print(f"{'='*80}")
                    
                    # 打印所有字段
                    for field_name, field_value in fields.items():
                        if field_value:
                            # 处理不同类型的字段值
                            if isinstance(field_value, dict):
                                # 如果是字典，尝试获取name或value字段
                                if 'name' in field_value:
                                    print(f"{field_name}: {field_value['name']}")
                                elif 'value' in field_value:
                                    print(f"{field_name}: {field_value['value']}")
                                else:
                                    print(f"{field_name}: {field_value}")
                            elif isinstance(field_value, list):
                                # 如果是列表，打印每个元素
                                print(f"{field_name}:")
                                for item in field_value:
                                    if isinstance(item, dict) and 'name' in item:
                                        print(f"  - {item['name']}")
                                    else:
                                        print(f"  - {item}")
                            else:
                                # 其他类型直接打印
                                print(f"{field_name}: {field_value}")
                    
                    print(f"{'='*80}")
                
                return issues
            else:
                print(f"API访问失败，状态码: {response.status_code}")
                print(f"响应内容: {response.text}")
                return []
        except Exception as e:
            print(f"发生错误: {str(e)}")
            import traceback
            traceback.print_exc()
            return []

# 测试代码
if __name__ == "__main__":
    # JIRA配置
    JIRA_URL = "http://172.18.169.8:6899"
    USERNAME = "毛德超"
    PASSWORD = "Ma@La0da521"
    
    # 创建JiraAuth实例
    jira = JiraAuth(JIRA_URL, USERNAME, PASSWORD)
    
    # 登录
    if jira.login():
        # 获取项目列表
        jira.get_projects()
        
        # 构建JQL查询
        jql = "issuetype in ('编码任务', 'BUG及数据问题') AND assignee in ('毛德超', '聂满存', '薛益明', '王志伟') AND status in ('新增', '重新打开', '开发中', '测试不通过')"
        
        print("\n查询条件:")
        print(jql)
        print()
        
        # 获取问题
        jira.get_issues(jql)
