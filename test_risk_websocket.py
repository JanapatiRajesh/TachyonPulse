import asyncio
import json
import websockets

async def main():

    uri = "ws://127.0.0.1:8000/ws/risk-alerts/5408"

    async with websockets.connect(uri) as websocket:

        message = await websocket.recv()
        print("Connection:", message)

        print("\nWaiting for risk notification...")

        alert = await websocket.recv()

        print("\nRisk Notification Received:")
        print(json.dumps(json.loads(alert), indent=4))


asyncio.run(main())