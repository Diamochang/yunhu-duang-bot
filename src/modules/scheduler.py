import pytz
from datetime import datetime, timedelta
from typing import Dict, Any, List
import random
from .user_manager import user_manager
from .yunhu_client import bot_client, developer_manager

# config_manager将在使用时传入

class TimeScheduler:
    """时间调度器"""
    
    def __init__(self, config_manager):
        self.config_manager = config_manager
        self.sleep_mode_config = self.config_manager.get_sleep_mode_config()
        self.messages_config = self.config_manager.get_messages()
    
    def get_current_hour_in_timezone(self, timezone_str: str) -> int:
        """获取指定时区的当前小时"""
        tz = pytz.timezone(timezone_str)
        now = datetime.now(tz)
        return now.hour
    
    def should_send_at_hour(self, hour: int, frequency: int, timezone_str: str) -> bool:
        """判断在指定小时是否应该发送消息"""
        # 计算应该发送的时间点
        if frequency == 12:
            # 每个小时都发送
            return True
        elif frequency == 7:
            # 每2小时发送一次 (0, 2, 4, 6, 8, 10)
            send_hours = [0, 2, 4, 6, 8, 10]
            return hour in send_hours
        elif frequency == 4:
            # 每3小时发送一次 (0, 3, 6, 9)
            send_hours = [0, 3, 6, 9]
            return hour in send_hours
        elif frequency == 2:
            # 每6小时发送一次 (0, 6)
            send_hours = [0, 6]
            return hour in send_hours
        else:
            # 默认每小时发送
            return True
    
    def generate_duang_message(self, hour: int) -> str:
        """生成duang~消息"""
        # 12小时制
        hour_12 = hour % 12
        if hour_12 == 0:
            hour_12 = 12
            
        # 根据小时数叠加duang~
        duang_count = hour_12
        duang_str = "duang~" * duang_count
        
        template = self.messages_config.get('time_announcement_template', '{duang}')
        return template.format(hour=hour_12, duang=duang_str)
    
    def send_scheduled_messages(self) -> Dict[str, Any]:
        """发送定时消息"""
        results = {
            'private_sent': 0,
            'group_sent': 0,
            'errors': []
        }
        
        current_time = datetime.now(pytz.UTC)
        
        # 发送私聊报时
        for user_id, user_state in user_manager.user_states.items():
            try:
                if self._should_send_to_user(user_id, user_state, current_time):
                    message = self.generate_duang_message(
                        self.get_current_hour_in_timezone(user_state['timezone'])
                    )
                    if bot_client:
                        response = bot_client.send_message(user_id, 'user', message)
                        if response.get('code') == 1:
                            results['private_sent'] += 1
                        else:
                            results['errors'].append(f"发送给用户 {user_id} 失败: {response.get('msg')}")
            except Exception as e:
                results['errors'].append(f"处理用户 {user_id} 时出错: {str(e)}")
        
        # 发送群聊报时
        for group_id, group_state in user_manager.group_states.items():
            try:
                if self._should_send_to_group(group_id, group_state, current_time):
                    message = self.generate_duang_message(
                        self.get_current_hour_in_timezone(group_state['timezone'])
                    )
                    if bot_client:
                        response = bot_client.send_message(group_id, 'group', message)
                        if response.get('code') == 1:
                            results['group_sent'] += 1
                        else:
                            results['errors'].append(f"发送给群 {group_id} 失败: {response.get('msg')}")
            except Exception as e:
                results['errors'].append(f"处理群 {group_id} 时出错: {str(e)}")
        
        return results
    
    def _should_send_to_user(self, user_id: str, user_state: Dict[str, Any], current_time: datetime) -> bool:
        """判断是否应该向用户发送消息"""
        current_hour = self.get_current_hour_in_timezone(user_state['timezone'])
        return self.should_send_at_hour(current_hour, user_state['frequency'], user_state['timezone'])
    
    def _should_send_to_group(self, group_id: str, group_state: Dict[str, Any], current_time: datetime) -> bool:
        """判断是否应该向群发送消息"""
        current_hour = self.get_current_hour_in_timezone(group_state['timezone'])
        return self.should_send_at_hour(current_hour, group_state['frequency'], group_state['timezone'])
    
    def send_sleep_reminders(self) -> Dict[str, Any]:
        """发送催睡提醒"""
        results = {
            'group_reminders': 0,
            'personal_reminders': 0,
            'errors': []
        }
        
        current_time_beijing = datetime.now(pytz.timezone('Asia/Shanghai'))
        current_hour_minute = current_time_beijing.strftime('%H:%M')
        
        # 检查是否是催睡时间
        if current_hour_minute not in self.sleep_mode_config.get('reminder_times', []):
            return results
        
        # 发送群聊催睡提醒
        active_groups = user_manager.get_active_group_sleep_groups()
        for group_id in active_groups:
            try:
                reminder_msg = self.sleep_mode_config.get('reminder_message', '该睡觉啦！')
                if bot_client:
                    response = bot_client.send_message(group_id, 'group', reminder_msg)
                    if response.get('code') == 1:
                        results['group_reminders'] += 1
                    else:
                        results['errors'].append(f"群 {group_id} 催睡提醒发送失败: {response.get('msg')}")
            except Exception as e:
                results['errors'].append(f"处理群 {group_id} 催睡提醒时出错: {str(e)}")
        
        # 发送个人催睡提醒（使用开发者账户）
        if developer_manager and developer_manager.ensure_logged_in():
            active_users = user_manager.get_active_sleep_users()
            for user_id in active_users:
                try:
                    reminder_msg = self.sleep_mode_config.get('reminder_message', '该睡觉啦！')
                    # 使用开发者账户发送
                    dev_response = self._send_with_developer_account(user_id, reminder_msg)
                    if dev_response.get('code') == 1:
                        results['personal_reminders'] += 1
                    else:
                        results['errors'].append(f"用户 {user_id} 个人催睡提醒发送失败: {dev_response.get('msg')}")
                except Exception as e:
                    results['errors'].append(f"处理用户 {user_id} 个人催睡提醒时出错: {str(e)}")
        
        return results
    
    def _send_with_developer_account(self, user_id: str, message: str) -> Dict[str, Any]:
        """使用开发者账户发送消息"""
        if not developer_manager or not developer_manager.token:
            return {"code": -1, "msg": "开发者账户未登录"}
        
        url = "https://chat-go.jwzhd.com/v1/msg/send-message"
        payload = {
            "token": developer_manager.token,
            "recvId": user_id,
            "recvType": 1,  # user
            "contentType": 1,  # text
            "content": {
                "text": message
            }
        }
        
        try:
            import requests
            response = requests.post(url, json=payload, timeout=10)
            return response.json()
        except Exception as e:
            return {"code": -1, "msg": f"发送失败: {str(e)}"}

# 调度器需要在使用时传入config_manager
# scheduler = TimeScheduler(config_manager)