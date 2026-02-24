import pytz
from typing import Dict, Any, Optional
from datetime import datetime

# config_manager将在使用时传入

class UserManager:
    """用户状态管理器"""
    
    def __init__(self, config_manager):
        self.config_manager = config_manager
        # 用户状态存储 {user_id: {settings}}
        self.user_states: Dict[str, Dict[str, Any]] = {}
        
        # 群组状态存储 {group_id: {settings}}
        self.group_states: Dict[str, Dict[str, Any]] = {}
        
        # 催睡模式申请 {user_id: pending}
        self.sleep_applications: Dict[str, bool] = {}
        
        # 初始化默认配置
        bot_config = self.config_manager.get_bot_config()
        self.default_timezone = bot_config.get('default_timezone', 'Asia/Shanghai')
        self.default_private_freq = bot_config.get('default_private_frequency', 12)
        self.default_group_freq = bot_config.get('default_group_frequency', 2)
    
    def get_user_state(self, user_id: str) -> Dict[str, Any]:
        """获取用户状态，如果不存在则创建默认状态"""
        if user_id not in self.user_states:
            self.user_states[user_id] = {
                'timezone': self.default_timezone,
                'frequency': self.default_private_freq,
                'sleep_mode_enabled': False,
                'personal_sleep_enabled': False,
                'created_at': datetime.now().isoformat()
            }
        return self.user_states[user_id]
    
    def get_group_state(self, group_id: str) -> Dict[str, Any]:
        """获取群组状态，如果不存在则创建默认状态"""
        if group_id not in self.group_states:
            self.group_states[group_id] = {
                'timezone': self.default_timezone,
                'frequency': self.default_group_freq,
                'sleep_mode_enabled': False,
                'admin_only_commands': True,
                'created_at': datetime.now().isoformat()
            }
        return self.group_states[group_id]
    
    def set_user_timezone(self, user_id: str, timezone: str) -> bool:
        """设置用户时区"""
        try:
            pytz.timezone(timezone)  # 验证时区有效性
            user_state = self.get_user_state(user_id)
            user_state['timezone'] = timezone
            return True
        except pytz.exceptions.UnknownTimeZoneError:
            return False
    
    def set_group_timezone(self, group_id: str, timezone: str, requester_id: str) -> bool:
        """设置群组时区（需要管理员权限）"""
        try:
            pytz.timezone(timezone)  # 验证时区有效性
            group_state = self.get_group_state(group_id)
            # 这里应该检查权限，简化处理
            group_state['timezone'] = timezone
            return True
        except pytz.exceptions.UnknownTimeZoneError:
            return False
    
    def set_user_frequency(self, user_id: str, frequency: int) -> bool:
        """设置用户发送频率"""
        if frequency not in [4, 8, 12]:
            return False
        user_state = self.get_user_state(user_id)
        user_state['frequency'] = frequency
        return True
    
    def set_group_frequency(self, group_id: str, frequency: int, requester_id: str) -> bool:
        """设置群组发送频率（需要管理员权限）"""
        if frequency not in [2, 4]:
            return False
        group_state = self.get_group_state(group_id)
        # 这里应该检查权限，简化处理
        group_state['frequency'] = frequency
        return True
    
    def enable_sleep_mode(self, chat_id: str, is_group: bool = False) -> bool:
        """启用催睡模式"""
        if is_group:
            state = self.get_group_state(chat_id)
        else:
            state = self.get_user_state(chat_id)
        state['sleep_mode_enabled'] = True
        return True
    
    def disable_sleep_mode(self, chat_id: str, is_group: bool = False) -> bool:
        """禁用催睡模式"""
        if is_group:
            state = self.get_group_state(chat_id)
        else:
            state = self.get_user_state(chat_id)
        state['sleep_mode_enabled'] = False
        return True
    
    def apply_personal_sleep(self, user_id: str) -> dict:
        """申请个人催睡模式，增加用户条件检查"""
        # 检查用户是否满足申请条件
        user_check_result = self._check_user_eligibility(user_id)
        
        if not user_check_result['eligible']:
            return {
                'success': False,
                'reason': user_check_result['reason'],
                'message': user_check_result['message']
            }
        
        # 如果满足条件，提交申请
        self.sleep_applications[user_id] = {
            'status': 'pending',
            'applied_at': datetime.now().isoformat(),
            'user_info': user_check_result['user_info']
        }
        
        return {
            'success': True,
            'message': '已提交催睡模式申请，请等待开发者审批。'
        }
    
    def approve_personal_sleep(self, user_id: str) -> bool:
        """批准个人催睡模式"""
        if user_id in self.sleep_applications:
            user_state = self.get_user_state(user_id)
            user_state['personal_sleep_enabled'] = True
            del self.sleep_applications[user_id]
            return True
        return False
    
    def get_active_sleep_users(self) -> list:
        """获取启用个人催睡的用户列表"""
        return [user_id for user_id, state in self.user_states.items() 
                if state.get('personal_sleep_enabled', False)]
    
    def get_active_group_sleep_groups(self) -> list:
        """获取启用群组催睡的群列表"""
        return [group_id for group_id, state in self.group_states.items() 
                if state.get('sleep_mode_enabled', False)]

# 用户管理器需要在使用时传入config_manager
# user_manager = UserManager(config_manager)