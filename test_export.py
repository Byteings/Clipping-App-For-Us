import urllib.request
import json
import time

# Create a project
data = json.dumps({'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'requirements': {'number_of_clips': 10}}).encode('utf-8')
req = urllib.request.Request('http://localhost:3000/api/projects', data=data, headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
project = json.loads(r.read().decode())
project_id = project['project_id']
print('Project created:', project_id)

# Wait for processing to complete
print('Waiting for processing...')
for i in range(15):
    time.sleep(2)
    req = urllib.request.urlopen(f'http://localhost:3000/api/projects/{project_id}')
    project = json.loads(req.read().decode())
    print(f'  Attempt {i+1}: Status={project["status"]}, Clips={len(project.get("clips", []))}')
    if project['status'] == 'completed':
        break

# Test export endpoint
if project['status'] == 'completed':
    print()
    # Export with TikTok profile
    data = json.dumps({'profile_name': 'tiktok'}).encode('utf-8')
    req = urllib.request.Request(
        f'http://localhost:3000/api/projects/{project_id}/export',
        data=data, headers={'Content-Type': 'application/json'}, method='POST'
    )
    try:
        r = urllib.request.urlopen(req)
        response = r.read().decode()
        print('TikTok export:', response)
    except urllib.error.HTTPError as e:
        print(f'TikTok export error: {e.code} - {e.read().decode()}')
    
    # Export with YouTube Shorts profile
    data = json.dumps({'profile_name': 'youtube_shorts'}).encode('utf-8')
    req = urllib.request.Request(
        f'http://localhost:3000/api/projects/{project_id}/export',
        data=data, headers={'Content-Type': 'application/json'}, method='POST'
    )
    try:
        r = urllib.request.urlopen(req)
        response = r.read().decode()
        print('YouTube Shorts export:', response)
    except urllib.error.HTTPError as e:
        print(f'YouTube Shorts export error: {e.code} - {e.read().decode()}')
    
    # Export with Instagram Reels profile
    data = json.dumps({'profile_name': 'instagram_reels'}).encode('utf-8')
    req = urllib.request.Request(
        f'http://localhost:3000/api/projects/{project_id}/export',
        data=data, headers={'Content-Type': 'application/json'}, method='POST'
    )
    try:
        r = urllib.request.urlopen(req)
        response = r.read().decode()
        print('Instagram Reels export:', response)
    except urllib.error.HTTPError as e:
        print(f'Instagram Reels export error: {e.code} - {e.read().decode()}')
else:
    print('Processing did not complete in time')