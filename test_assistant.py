import urllib.request
import json

# Create a project
data = json.dumps({'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'requirements': {'number_of_clips': 10}}).encode('utf-8')
req = urllib.request.Request('http://localhost:3000/api/projects', data=data, headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
response = r.read().decode()
project = json.loads(response)
project_id = project['project_id']
print('Project ID:', project_id)

# Test assistant - make processing complete first
import time
print('Waiting for processing to complete...')
time.sleep(5)

# Check status
req = urllib.request.urlopen(f'http://localhost:3000/api/projects/{project_id}')
project = json.loads(req.read().decode())
print('Project status:', project['status'])
print('Clips:', len(project.get('clips', [])))

# Test assistant endpoint
if project['status'] == 'completed' and project.get('clips'):
    # Test "make clip 1 more engaging"
    data = json.dumps({'projectId': project_id, 'message': 'Make clip 1 more engaging'}).encode('utf-8')
    req = urllib.request.Request('http://localhost:3000/api/assistant', data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        r = urllib.request.urlopen(req)
        response = r.read().decode()
        print('Assistant response:', response)
    except urllib.error.HTTPError as e:
        print(f'Error: {e.code} - {e.read().decode()}')
    
    # Test "add captions"
    data = json.dumps({'projectId': project_id, 'message': 'Add captions to clip 1'}).encode('utf-8')
    req = urllib.request.Request('http://localhost:3000/api/assistant', data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        r = urllib.request.urlopen(req)
        response = r.read().decode()
        print('Assistant response:', response)
    except urllib.error.HTTPError as e:
        print(f'Error: {e.code} - {e.read().decode()}')
    
    # Test "make bigger"
    data = json.dumps({'projectId': project_id, 'message': 'Make the captions bigger'}).encode('utf-8')
    req = urllib.request.Request('http://localhost:3000/api/assistant', data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        r = urllib.request.urlopen(req)
        response = r.read().decode()
        print('Assistant response:', response)
    except urllib.error.HTTPError as e:
        print(f'Error: {e.code} - {e.read().decode()}')
else:
    print('Processing not completed yet, skipping assistant tests')