import urllib.request
import json

# Quick test - create a project
data = json.dumps({'video_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'requirements': {'number_of_clips': 10}}).encode('utf-8')
req = urllib.request.Request('http://localhost:3000/api/projects', data=data, headers={'Content-Type': 'application/json'}, method='POST')
r = urllib.request.urlopen(req)
project = json.loads(r.read().decode())
print('Project creation API working')
print(f'  Project ID: {project["project_id"]}')
print(f'  Status: {project["status"]}')

# Test health
req3 = urllib.request.urlopen('http://localhost:3000/health')
health = json.loads(req3.read().decode())
print('Health check API working')
print(f'  Status: {health["status"]}')