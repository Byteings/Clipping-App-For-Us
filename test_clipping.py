import urllib.request
import json
import time

# Create a new project
data = json.dumps({'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'requirements': {'number_of_clips': 10, 'duration_min': 30, 'duration_max': 60}}).encode('utf-8')
req = urllib.request.Request('http://localhost:3000/api/projects', data=data, headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
response = r.read().decode()
print('Create project:', response)

# Start processing
project_id = json.loads(response)['project_id']

# Check project status after processing
time.sleep(3)

req = urllib.request.urlopen(f'http://localhost:3000/api/projects/{project_id}')
response = req.read().decode()
project = json.loads(response)
print('Project status:', project['status'])
print('Number of clips:', len(project.get('clips', [])))

if project.get('clips'):
    print()
    for clip in project['clips'][:3]:
        vs = clip.get('viral_score', 0)
        print(f'Clip {clip["id"]}: score={vs}, start={clip.get("start")}s, end={clip.get("end")}s')
        print(f'  Title: {clip.get("title", "")[:50]}')
        print(f'  Component scores: {clip.get("component_scores", {})}')