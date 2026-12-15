from channels.generic.websocket import AsyncWebsocketConsumer
import json

class OrderConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Join the "orders" group
        self.room_group_name = 'orders'
        
        # Add to group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        # Accept connection
        await self.accept()
        
        # Send initial connection message
        await self.send(text_data=json.dumps({
            'type': 'connection',
            'message': 'Connected to order notifications'
        }))
    
    async def disconnect(self, close_code):
        # Leave the "orders" group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    # Receive message from WebSocket (from browser)
    async def receive(self, text_data):
        pass
    
    # Receive message from room group (from server)
    async def order_update(self, event):
        message = event['message']
        
        # Send message to WebSocket (to browser)
        await self.send(text_data=json.dumps({
            'type': 'order_update',
            'message': message
        }))