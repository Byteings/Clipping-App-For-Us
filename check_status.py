import urllib.request
import json

# Create a project
data = json.dumps({'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'requirements': {'number_of_clips': 10}}).encode('utf-8')
req = urllib.request.Request('http://localhost:3000/api/projects', data=data, headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
response = r.read().decode()
project_id = json.loads(response)['project_id']
print('Project ID:', project_id)

# Check status 10 times with delay
import time
for i in range(10):
    time.sleep(2)
    req = urllib.request.urlopen(f'http://localhost:3000/api/projects/{project_id}')
    response = req.read().decode()
    project = json.loads(response)
    print(f'Attempt {i+1}: Status={project["status"]}, Clips={len(project.get("clips", []))}')
    if project['status'] != 'initializing':
        break