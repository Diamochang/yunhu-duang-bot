from typing import Dict, Any
from .user_manager import user_manager
from .yunhu_client import bot_client, developer_manager
import pytz

# config_manager将在使用时传入

class MessageHandler:
    """消息处理器"""
    
    def __init__(self, config_manager):
        self.config_manager = config_manager
        self.instruction_ids = self.config_manager.get_instruction_ids()
    
    def handle_message(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """处理接收到的消息事件"""
        try:
            # 解析消息事件
            header = event.get('header', {})
            event_data = event.get('event', {})
            
            event_type = header.get('eventType')
            
            if event_type == 'message.receive.normal':
                return self._handle_normal_message(event_data)
            elif event_type == 'message.receive.instruction':
                return self._handle_instruction_message(event_data)
            elif event_type == 'bot.followed':
                return self._handle_bot_followed(event_data)
            elif event_type == 'group.join':
                return self._handle_group_join(event_data)
            else:
                return {"code": 0, "msg": "未处理的事件类型"}
                
        except Exception as e:
            return {"code": -1, "msg": f"处理消息时出错: {str(e)}"}
    
    def _handle_normal_message(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理普通消息"""
        content = event_data.get('textContent', '')
        sender_id = event_data.get('senderId')
        recv_id = event_data.get('recvId')
        recv_type = event_data.get('recvType')
        
        # 简单的问候回复
        if any(keyword in content.lower() for keyword in ['/Duang', '/duang']):
            response = "Duang！我是云湖报时机器人，我可以为你提供整点报时服务。我使用 AGPLv3+ 开源，仓库是 https://github.com/Diamochang/yunhu-duang-bot。"
            self._send_reply(recv_id, recv_type, response)
        
        return {"code": 1, "msg": "处理完成"}
    
    def _handle_instruction_message(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理指令消息"""
        instruction_id = event_data.get('instructionId')
        sender_id = event_data.get('senderId')
        recv_id = event_data.get('recvId')
        recv_type = event_data.get('recvType')
        
        # 获取指令参数
        params = event_data.get('params', [])
        
        if instruction_id == self.instruction_ids.get('timezone_instruction_id'):
            return self._handle_timezone_instruction(sender_id, recv_id, recv_type, params)
        elif instruction_id == self.instruction_ids.get('frequency_instruction_id'):
            return self._handle_frequency_instruction(sender_id, recv_id, recv_type, params)
        elif instruction_id == self.instruction_ids.get('enable_sleep_instruction_id'):
            return self._handle_enable_sleep_instruction(sender_id, recv_id, recv_type, params)
        elif instruction_id == self.instruction_ids.get('disable_sleep_instruction_id'):
            return self._handle_disable_sleep_instruction(sender_id, recv_id, recv_type, params)
        else:
            return {"code": 0, "msg": "未知指令"}
    
    def _handle_timezone_instruction(self, sender_id: str, recv_id: str, recv_type: str, params: list) -> Dict[str, Any]:
        """处理时区设置指令"""
        if not params:
            error_msg = self.config_manager.get_error_message('invalid_timezone')
            self._send_reply(recv_id, recv_type, error_msg)
            return {"code": 0, "msg": "缺少时区参数"}
        
        timezone_str = params[0]
        
        if recv_type == 'group':
            success = user_manager.set_group_timezone(recv_id, timezone_str, sender_id)
        else:
            success = user_manager.set_user_timezone(sender_id, timezone_str)
        
        if success:
            response = f"时区已设置为 {timezone_str}"
        else:
            error_msg = self.config_manager.get_error_message('invalid_timezone')
            response = error_msg
            
        self._send_reply(recv_id, recv_type, response)
        return {"code": 1 if success else 0, "msg": "时区设置完成"}
    
    def _handle_frequency_instruction(self, sender_id: str, recv_id: str, recv_type: str, params: list) -> Dict[str, Any]:
        """处理频率设置指令"""
        if not params:
            error_msg = self.config_manager.get_error_message('invalid_frequency')
            self._send_reply(recv_id, recv_type, error_msg)
            return {"code": 0, "msg": "缺少频率参数"}
        
        try:
            frequency = int(params[0])
        except ValueError:
            error_msg = self.config_manager.get_error_message('invalid_frequency')
            self._send_reply(recv_id, recv_type, error_msg)
            return {"code": 0, "msg": "频率参数必须是数字"}
        
        if recv_type == 'group':
            success = user_manager.set_group_frequency(recv_id, frequency, sender_id)
        else:
            success = user_manager.set_user_frequency(sender_id, frequency)
        
        if success:
            response = f"发送频率已设置为每12小时 {frequency} 个正点"
        else:
            error_msg = self.config_manager.get_error_message('invalid_frequency')
            response = error_msg
            
        self._send_reply(recv_id, recv_type, response)
        return {"code": 1 if success else 0, "msg": "频率设置完成"}
    
    def _handle_enable_sleep_instruction(self, sender_id: str, recv_id: str, recv_type: str, params: list) -> Dict[str, Any]:
        """处理启用催睡模式指令"""
        if recv_type == 'group':
            # 群聊催睡模式
            success = user_manager.enable_sleep_mode(recv_id, is_group=True)
            if success:
                response = "群聊催睡模式已启用！将在凌晨1:00、2:00、3:00发送催睡提醒。"
            else:
                response = "启用催睡模式失败"
        else:
            # 私人催睡模式申请
            success = user_manager.apply_personal_sleep(sender_id)
            if success:
                # 向开发者发送申请
                self._send_application_to_developer(sender_id)
                response = "已提交催睡模式申请，请等待开发者审批。"
            else:
                response = "申请提交失败"
        
        self._send_reply(recv_id, recv_type, response)
        return {"code": 1 if success else 0, "msg": "催睡模式处理完成"}
    
    def _handle_disable_sleep_instruction(self, sender_id: str, recv_id: str, recv_type: str, params: list) -> Dict[str, Any]:
        """处理禁用催睡模式指令"""
        if recv_type == 'group':
            success = user_manager.disable_sleep_mode(recv_id, is_group=True)
        else:
            success = user_manager.disable_sleep_mode(sender_id, is_group=False)
        
        if success:
            response = "催睡模式已禁用"
        else:
            response = "禁用催睡模式失败"
            
        self._send_reply(recv_id, recv_type, response)
        return {"code": 1 if success else 0, "msg": "催睡模式禁用完成"}
    
    def _send_reply(self, recv_id: str, recv_type: str, content: str):
        """发送回复消息"""
        if bot_client:
            bot_client.send_message(recv_id, recv_type, content)
    
    def _send_application_to_developer(self, user_id: str):
        """向开发者发送催睡模式申请"""
        if developer_manager and bot_client:
            application_msg = f"用户 {user_id} 申请使用私人催睡模式，请审批。"
            # 发送给开发者（这里假设开发者ID已知）
            developer_config = self.config_manager.get_developer_config()
            developer_id = developer_config.get('developer_user_id')
            if developer_id:
                bot_client.send_message(developer_id, 'user', application_msg)

# 消息处理器需要在使用时传入config_manager
# message_handler = MessageHandler(config_manager)