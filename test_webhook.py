import asyncio
import json
import os
import sys
import urllib.request
from dotenv import load_dotenv

sdk_path = os.path.abspath(os.path.join(os.getcwd(), "..", "rocketride-server", "packages", "client-python", "src"))
if sdk_path not in sys.path:
    sys.path.insert(0, sdk_path)

from rocketride import RocketRideClient

async def run():
    load_dotenv()
    
    with open("generated_pipeline.pipe", "r") as f:
        pipeline_data = json.load(f)
        
    client = RocketRideClient("ws://localhost:8080/ws")
    try:
        await client.connect()
        # Get the token of the running pipeline
        print("Connecting to pipeline...")
        res = await client.use(pipeline=pipeline_data, use_existing=True)
        token = res.get("token")
        print(f"Got token: {token}")
        
        # Now send the HTTP request WITH the token
        url = "http://localhost:5565/pipe/process"
        data = "Tell me a short joke about rockets.".encode('utf-8')
        
        req = urllib.request.Request(url, data=data, method='POST')
        req.add_header('Content-Type', 'text/plain')
        req.add_header('Authorization', f'Bearer {token}')
        
        try:
            print(f"Sending POST request to {url}...")
            with urllib.request.urlopen(req) as response:
                print(f"Status Code: {response.getcode()}")
                print("Response Body:")
                print(response.read().decode('utf-8'))
        except Exception as e:
            print(f"Error: {e}")
            if hasattr(e, 'read'):
                print(e.read().decode('utf-8'))
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(run())
