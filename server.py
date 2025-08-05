import asyncio
import websockets
import os
import json

PORT = int(os.environ.get("PORT", 10000))

connections = set()
players = {}

async def handler(websocket, path):
    connections.add(websocket)
    player_id = id(websocket)
    players[player_id] = {"x": 100, "y": 100}
    print(f"Игрок {player_id} подключился")

    try:
        async for message in websocket:
            data = json.loads(message)
            players[player_id] = {"x": data["x"], "y": data["y"]}

            # отправляем всем текущее состояние игроков
            msg = json.dumps(players)
            await asyncio.gather(*(ws.send(msg) for ws in connections))
    except Exception as e:
        print(f"Ошибка у игрока {player_id}: {e}")
    finally:
        print(f"Игрок {player_id} отключился")
        connections.discard(websocket)   # <-- безопасное удаление
        players.pop(player_id, None)

async def main():
    async with websockets.serve(handler, "0.0.0.0", PORT):
        print(f"Сервер запущен на порту {PORT}")
        await asyncio.Future()

asyncio.run(main())