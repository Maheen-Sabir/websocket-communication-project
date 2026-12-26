"""
Project 2 - WebSocket server (ws:// or wss://)

Run without TLS:   python ws_server.py
Run with TLS:      python ws_server.py --tls     (needs cert.pem and key.pem from https-communication-project)

What it does:
  1. Echoes back every message the client sends (client -> server -> client)
  2. Every 5 seconds it PUSHES a "heartbeat" to the client WITHOUT being asked.
     This is the big difference from plain HTTP: the server can talk first.
"""
import asyncio
import json
import ssl
import sys
from datetime import datetime

import websockets

HOST = "localhost"
PORT = 8765


def now():
    return datetime.now().isoformat(timespec="milliseconds")


async def heartbeat(ws):
    """Server -> client messages that the client never asked for."""
    n = 0
    while True:
        await asyncio.sleep(5)
        n += 1
        await ws.send(json.dumps({"type": "heartbeat", "n": n, "server_time": now()}))


async def handler(ws):
    print(f"[{now()}] client connected from {ws.remote_address}")
    hb_task = asyncio.create_task(heartbeat(ws))
    try:
        async for message in ws:  # loop ends when the client disconnects
            print(f"[{now()}] received: {message}")
            await ws.send(json.dumps({"type": "echo", "data": message, "server_time": now()}))
    except websockets.ConnectionClosed:
        pass
    finally:
        hb_task.cancel()
        print(f"[{now()}] client disconnected")


async def main():
    use_tls = "--tls" in sys.argv
    ssl_context = None
    if use_tls:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
        ssl_context.load_cert_chain("cert.pem", "key.pem")

    scheme = "wss" if use_tls else "ws"
    async with websockets.serve(handler, HOST, PORT, ssl=ssl_context):
        print(f"WebSocket server running on {scheme}://{HOST}:{PORT}")
        await asyncio.Future()  # run forever


if __name__ == "__main__":
    asyncio.run(main())
