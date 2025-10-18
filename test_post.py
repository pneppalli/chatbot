import json
import urllib.request
import sys

url = 'http://127.0.0.1:8001/chat'
data = json.dumps({'message': 'Hello from test', 'use_basic': False}).encode('utf-8')
req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print('STATUS', resp.status)
        print(resp.read().decode())
except Exception as e:
    print('ERROR', repr(e))
    sys.exit(1)
