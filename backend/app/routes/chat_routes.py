# from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
# from sqlalchemy.orm import Session
# from ..deps import get_db
# from .. import crud
# from ..auth import decode_token
#
# router = APIRouter(tags=["chat"])
#
# @router.websocket("/chat/ws/{session_id}")
# async def websocket_chat(websocket: WebSocket, session_id: str):
#     await websocket.accept()
#     try:
#         # first message expected to include token
#         data = await websocket.receive_json()
#         token = data.get("token")
#         if not token:
#             await websocket.close(code=1008)
#             return
#         try:
#             payload = decode_token(token)
#             student_id = int(payload.get("sub"))
#         except Exception:
#             await websocket.close(code=1008)
#             return
#         # Now accept further messages
#         await websocket.send_json({"type": "info", "message": "auth_ok", "student_id": student_id})
#         while True:
#             msg = await websocket.receive_json()
#             # echo for demo. In real app pass to AI service and store in DB
#             await websocket.send_json({"type": "message", "from": "ai", "message": f"Echo: {msg.get('message')}"})
#     except WebSocketDisconnect:
#         return