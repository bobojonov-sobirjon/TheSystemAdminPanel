import asyncio
from fastapi import WebSocket

class ChatHub:
    def __init__(self):
        self.admins: set[WebSocket] = set()
        self.visitors: dict[str, set[WebSocket]] = {}
        self._loop: asyncio.AbstractEventLoop | None = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop

    def add_admin(self, ws: WebSocket) -> None:
        self.admins.add(ws)

    def add_visitor(self, token: str, ws: WebSocket) -> None:
        self.visitors.setdefault(token, set()).add(ws)

    def drop(self, ws: WebSocket, token: str | None = None) -> None:
        self.admins.discard(ws)
        if token and token in self.visitors:
            self.visitors[token].discard(ws)

    async def publish(self, payload: dict, visitor_token: str | None = None) -> None:
        targets = list(self.admins)
        if visitor_token:
            targets.extend(list(self.visitors.get(visitor_token, ())))
        dead: list[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.drop(ws, visitor_token)

    def notify(self, payload: dict, visitor_token: str | None = None) -> None:
        loop = self._loop
        if not loop or not loop.is_running():
            return
        asyncio.run_coroutine_threadsafe(self.publish(payload, visitor_token), loop)


hub = ChatHub()
