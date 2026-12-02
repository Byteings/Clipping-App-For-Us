import urllib.request
import json
import time

project_id = 'proj_1796221930.082117'

# Check status 15 times with 2-second delay
for i in range(15):
    try:
        req = urllib.request.urlopen(f'http://localhost:3000/api/projects/{project_id}')
        response = req.read().decode()
        project = json.loads(response)
        print(f'Attempt {i+1}: Status={project["status"]}, Clips={len(project.get("clips", []))}, Stage={project.get("current_stage", "N/A")}')
    except Exception as e:
        print(f'Attempt {i+1}: Error {e}')
    
    if project['status'] != 'initializing':
        break
    
    time.sleep(2)