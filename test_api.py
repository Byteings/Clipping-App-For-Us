import urllib.request
import json

# Create a project with video_url in the body
data = json.dumps({'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'requirements': {'number_of_clips': 10}}).encode('utf-8')
req = urllib.request.Request('http://localhost:3000/api/projects', data=data, headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
response = r.read().decode()
project = json.loads(response)
print('Project created:', project.get('project_id'))
print('Status:', project.get('status'))

# Now try to start processing
import time
time.sleep(1)
req2 = urllib.request.Request(f'http://localhost:3000/api/projects/{project.get("project_id")}/process', data=b'{}', headers={'Content-Type': 'application/json'}, method='POST')
try:
    r2 = urllib.request.urlopen(req2)
    print('Processing started:', r2.read().decode())
except urllib.error.HTTPError as e:
    print(f'Error: {e.code} - {e.read().decode()}')