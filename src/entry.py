from workers import DurableObject, Response, WorkerEntrypoint
import json
import asyncio
from datetime import datetime
from .modules.config import ConfigManager
from .modules.message_handler import message_handler
from .modules.scheduler import scheduler
from .modules.yunhu_client import YunhuBotClient, DeveloperManager

"""
 * Welcome to Cloudflare Workers! This is your first Durable Objects application.
 *
 * - Run `npm run dev` in your terminal to start a development server
 * - Open a browser tab at http://localhost:8787/ to see your Durable Object in action
 * - Run `npm run deploy` to publish your application
 *
 * Learn more at https://developers.cloudflare.com/durable-objects
"""

"""
 * Env provides a mechanism to reference bindings declared in wrangler.jsonc within Python
 *
 * @typedef {Object} Env
 * @property {DurableObjectNamespace} MY_DURABLE_OBJECT - The Durable Object namespace binding
"""

# A Durable Object's behavior is defined in an exported Python class
class MyDurableObject(DurableObject):
    """
     * The constructor is invoked once upon creation of the Durable Object, i.e. the first call to
     * `DurableObjectStub::get` for a given identifier (no-op constructors can be omitted)
     *
     * @param {DurableObjectState} ctx - The interface for interacting with Durable Object state
     * @param {Env} env - The interface to reference bindings declared in wrangler.jsonc
    """
    def __init__(self, ctx, env):
        super().__init__(ctx, env)
        self.last_schedule_check = None
        self.last_sleep_check = None
        # 初始化配置管理器
        self.config_manager = ConfigManager(env)

    """
     * 处理定时任务检查
    """
    async def check_scheduled_tasks(self):
        from .modules.yunhu_client import bot_client, developer_manager
        
        # 初始化各模块
        config_manager = ConfigManager(self.env)
        from .modules.user_manager import UserManager
        user_manager = UserManager(config_manager)
        from .modules.message_handler import MessageHandler
        message_handler = MessageHandler(config_manager)
        from .modules.scheduler import TimeScheduler
        scheduler = TimeScheduler(config_manager)
        
        # 初始化客户端
        if not bot_client and hasattr(self.env, 'BOT_TOKEN'):
            from .modules.yunhu_client import bot_client as global_bot_client
            global_bot_client.__class__ = YunhuBotClient
            global_bot_client.__init__(self.env.BOT_TOKEN)
        
        # 初始化开发者管理器
        if not developer_manager and hasattr(self.env, 'DEVELOPER_PASSWORD'):
            from .modules.yunhu_client import developer_manager as global_dev_manager
            from .modules.config import config_manager
            developer_email = config_manager.get('developer.developer_email')
            if developer_email:
                global_dev_manager.__class__ = DeveloperManager
                global_dev_manager.__init__(developer_email, self.env)
        
        current_time = datetime.now()
        
        # 检查整点报时任务（每小时检查一次）
        if not self.last_schedule_check or \
           (current_time - self.last_schedule_check).seconds >= 3600:
            results = scheduler.send_scheduled_messages()
            self.last_schedule_check = current_time
            print(f"定时报时任务执行结果: {results}")
        
        # 检查催睡提醒任务（每分钟检查一次）
        if not self.last_sleep_check or \
           (current_time - self.last_sleep_check).seconds >= 60:
            sleep_results = scheduler.send_sleep_reminders()
            self.last_sleep_check = current_time
            if sleep_results['group_reminders'] > 0 or sleep_results['personal_reminders'] > 0:
                print(f"催睡提醒任务执行结果: {sleep_results}")
        
        return "Scheduled tasks checked"

    """
     * The Durable Object exposes an RPC method `say_hello` which will be invoked when a Durable
     *  Object instance receives a request from a Worker via the same method invocation on the stub
     *
     * @param {string} name - The name provided to a Durable Object instance from a Worker
     * @returns {Promise<string>} The greeting to be sent back to the Worker
    """
    async def say_hello(self, name):
        await self.check_scheduled_tasks()
        return f"Hello, {name}! Scheduled tasks checked."


class Default(WorkerEntrypoint):
    """
    * This is the standard fetch handler for a Cloudflare Worker
    *
    * @param {Request} request - The request submitted to the Worker from the client
    * @param {Env} env - The interface to reference bindings declared in wrangler.jsonc
    * @param {ExecutionContext} ctx - The execution context of the Worker
    * @returns {Promise<Response>} The response to be sent back to the client
    """
    async def fetch(self, request):
        # 处理不同的请求路径
        path = request.url.split('/')[-1]
        
        if path == 'webhook':
            # 处理云湖消息 webhook
            return await self.handle_webhook(request)
        elif path == 'health':
            # 健康检查
            return Response('OK', status=200)
        elif path == 'schedule':
            # 手动触发定时任务
            stub = self.env.MY_DURABLE_OBJECT.getByName("scheduler")
            result = await stub.check_scheduled_tasks()
            return Response(result)
        else:
            # 默认响应
            stub = self.env.MY_DURABLE_OBJECT.getByName("foo")
            greeting = await stub.say_hello("world")
            return Response(greeting)
    
    async def handle_webhook(self, request):
        """处理云湖消息 webhook"""
        try:
            # 初始化配置管理器
            config_manager = ConfigManager(self.env)
            from .modules.message_handler import MessageHandler
            message_handler = MessageHandler(config_manager)
            
            # 解析请求体
            body = await request.text()
            event_data = json.loads(body)
            
            # 处理消息
            result = message_handler.handle_message(event_data)
            
            # 触发定时任务检查
            stub = self.env.MY_DURABLE_OBJECT.getByName("scheduler")
            await stub.check_scheduled_tasks()
            
            return Response(json.dumps(result), status=200, headers={'Content-Type': 'application/json'})
            
        except Exception as e:
            error_response = {"code": -1, "msg": f"处理 webhook 时出错: {str(e)}"}
            return Response(json.dumps(error_response), status=500, headers={'Content-Type': 'application/json'})

