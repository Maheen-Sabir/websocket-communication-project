"""
Project 2 - WebSocket client

Run without TLS:   python ws_client.py
Run with TLS:      python ws_client.py --tls     (needs cert.pem from Project https-communication-project)

Type a message and press Enter. Type 'quit' to exit.
For every echo, the client prints the round-trip time (RTT) in milliseconds.
"""
import asyncio
import json
import ssl
import sys
import time

import websockets

HOST = "localhost"
PORT = 8765

sent_at = {}  # message text -> time it was sent


async def receive_loop(ws):
    async for raw in ws:
        msg = json.loads(raw)
        if msg["type"] == "echo":
            t0 = sent_at.pop(msg["data"], None)
            rtt = f"{(time.perf_counter() - t0) * 1000:.2f} ms" if t0 else "?"
            print(f"\n  <- echo: {msg['data']}   (RTT {rtt})")
        else:
            print(f"\n  <- server pushed: {msg}")


async def send_loop(ws):
    while True:
        text = await asyncio.to_thread(input, "> ")
        if text.strip().lower() == "quit":
            await ws.close()
            return
        sent_at[text] = time.perf_counter()
        await ws.send(text)


async def main():
    use_tls = "--tls" in sys.argv
    ssl_context = None
    if use_tls:
        # Trust only our own self-signed certificate
        ssl_context = ssl.create_default_context(cafile="cert.pem")

    scheme = "wss" if use_tls else "ws"
    url = f"{scheme}://{HOST}:{PORT}"
    async with websockets.connect(url, ssl=ssl_context) as ws:
        print(f"Connected to {url}. Type a message, or 'quit' to exit.")
        receiver = asyncio.create_task(receive_loop(ws))
        await send_loop(ws)
        receiver.cancel()


if __name__ == "__main__":
    asyncio.run(main())
