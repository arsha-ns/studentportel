
export function connectWebSocket(token) {
  const ws = new WebSocket(`ws://localhost:8000/ws?token=${token}`);
  ws.onopen = () => console.log("Connected to WebSocket");
  ws.onmessage = (msg) => console.log("Message:", msg.data);
  return ws;
}
