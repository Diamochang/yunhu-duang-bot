import requests
import json
from typing import Dict, Any, Optional
from datetime import datetime

class YunhuBotClient:
    """云湖机器人API客户端"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.base_url = "https://chat-go.jwzhd.com/openapi/v1/bot"
    
    def send_message(self, recv_id: str, recv_type: str, content: str) -> Dict[str, Any]:
        """发送消息"""
        url = f"{self.base_url}/sendMsg"
        payload = {
            "token": self.bot_token,
            "recvId": recv_id,
            "recvType": recv_type,  # "user" or "group"
            "contentType": "text",
            "content": {
                "text": content
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": -1, "msg": f"发送消息失败: {str(e)}"}

class YunhuUserClient:
    """云湖用户API客户端"""
    
    def __init__(self, user_token: str):
        self.user_token = user_token
        self.base_url = "https://chat-go.jwzhd.com/v1/user"
    
    def send_message(self, recv_id: str, recv_type: str, content: str) -> Dict[str, Any]:
        """使用用户Token发送消息"""
        url = "https://chat-go.jwzhd.com/v1/msg/send-message"
        payload = {
            "token": self.user_token,
            "recvId": recv_id,
            "recvType": 1 if recv_type == "user" else 2,  # 1=user, 2=group
            "contentType": 1,  # 1=text
            "content": {
                "text": content
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": -1, "msg": f"发送消息失败: {str(e)}"}
    
    def get_user_info(self) -> Dict[str, Any]:
        """获取用户信息"""
        url = f"{self.base_url}/info"
        headers = {"Authorization": f"Bearer {self.user_token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": -1, "msg": f"获取用户信息失败: {str(e)}"}

class DeveloperManager:
    """开发者账户管理器"""
    
    def __init__(self, email: str, env):
        self.email = email
        self.env = env
        self.token = None
        self.user_id = None
        self.last_login = None
    
    def get_password(self):
        """从环境Secret中获取密码"""
        return getattr(self.env, 'DEVELOPER_PASSWORD', None)
    
    def login(self) -> bool:
        """登录开发者账户"""
        password = self.get_password()
        if not password:
            print("开发者密码未设置")
            return False
            
        url = "https://chat-go.jwzhd.com/v1/user/email-login"
        payload = {
            "email": self.email,
            "password": password,
            "deviceId": "YunhuDuangBot",
            "platform": "linux"
        }
        
        try:
            response = requests.post(url, json=payload, timeout=15)
            result = response.json()
            
            if result.get("code") == 1:
                self.token = result["data"]["token"]
                # 获取用户ID
                user_info = self.get_user_info()
                if user_info.get("code") == 1:
                    self.user_id = user_info["data"]["id"]
                self.last_login = datetime.now().isoformat()
                return True
            return False
        except Exception as e:
            print(f"登录失败: {str(e)}")
            return False
    
    def get_user_info(self) -> Dict[str, Any]:
        """获取开发者用户信息"""
        if not self.token:
            return {"code": -1, "msg": "未登录"}
        
        url = "https://chat-go.jwzhd.com/v1/user/info"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": -1, "msg": f"获取用户信息失败: {str(e)}"}
    
    def is_token_valid(self) -> bool:
        """检查Token是否有效"""
        if not self.token:
            return False
        
        user_info = self.get_user_info()
        return user_info.get("code") == 1
    
    def ensure_logged_in(self) -> bool:
        """确保已登录，如果Token失效则重新登录"""
        if not self.is_token_valid():
            return self.login()
        return True

# 全局客户端实例（将在Worker初始化时设置）
bot_client: Optional[YunhuBotClient] = None
developer_manager: Optional[DeveloperManager] = None