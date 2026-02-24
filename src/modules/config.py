import os
from typing import Dict, Any

class ConfigManager:
    """配置管理器 - 从环境变量读取配置"""
    
    def __init__(self, env):
        self.env = env
    
    def get(self, key: str, default=None):
        """获取环境变量配置值"""
        # 将小写snake_case转换为大写snake_case
        env_key = key.upper()
        return getattr(self.env, env_key, default)
    
    def get_bot_config(self) -> Dict[str, Any]:
        """获取机器人配置"""
        return {
            'default_timezone': self.get('DEFAULT_TIMEZONE', 'Asia/Shanghai'),
            'default_private_frequency': int(self.get('DEFAULT_PRIVATE_FREQUENCY', '12')),
            'default_group_frequency': int(self.get('DEFAULT_GROUP_FREQUENCY', '2'))
        }
    
    def get_sleep_mode_config(self) -> Dict[str, Any]:
        """获取催睡模式配置"""
        times_str = self.get('SLEEP_REMINDER_TIMES', '01:00,02:00,03:00')
        return {
            'reminder_times': times_str.split(',') if times_str else [],
            'reminder_message': self.get('SLEEP_REMINDER_MESSAGE', '该睡觉啦！')
        }
    
    def get_developer_config(self) -> Dict[str, Any]:
        """获取开发者配置"""
        return {
            'developer_email': self.get('DEVELOPER_EMAIL', ''),
            'developer_user_id': ''
        }
    
    def get_instruction_ids(self) -> Dict[str, int]:
        """获取指令ID配置"""
        return {
            'timezone_instruction_id': int(self.get('TIMEZONE_INSTRUCTION_ID', '2315')),
            'frequency_instruction_id': int(self.get('FREQUENCY_INSTRUCTION_ID', '2314')),
            'enable_sleep_instruction_id': int(self.get('ENABLE_SLEEP_INSTRUCTION_ID', '2316')),
            'disable_sleep_instruction_id': int(self.get('DISABLE_SLEEP_INSTRUCTION_ID', '2317'))
        }
    
    def get_messages(self) -> Dict[str, str]:
        """获取消息模板"""
        return {
            'time_announcement_template': self.get('TIME_ANNOUNCEMENT_TEMPLATE', '现在是{hour}点，{duang}')
        }
    
    def get_error_message(self, error_key: str) -> str:
        """获取错误消息 - 内置在代码中"""
        error_messages = {
            'invalid_timezone': '无效的时区，请使用标准时区名称',
            'invalid_frequency': '无效的频率设置，请选择 2/4/12 个正点',
            'unauthorized': '您没有权限执行此操作',
            'unknown_error': '发生未知错误'
        }
        return error_messages.get(error_key, '发生未知错误')

# 配置管理器需要在Worker初始化时传入env对象
config_manager = None