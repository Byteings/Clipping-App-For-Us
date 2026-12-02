import urllib.request
import json

project_id = 'proj_1796221930.082117'

# Get project details
req = urllib.request.urlopen(f'http://localhost:3000/api/projects/{project_id}')
response = req.read().decode()
project = json.loads(response)

print('Project status:', project['status'])
print('Number of clips:', len(project.get('clips', [])))
print('Current stage:', project.get('current_stage', 'N/A'))

if project.get('clips'):
    print()
    print('Clip details:')
    for clip in project['clips']:
        vs = clip.get('viral_score', 0)
        cs = clip.get('component_scores', {})
        print(f'  {clip["id"]}: score={vs}, start={clip.get("start")}s, end={clip.get("end")}s')
        print(f'    Title: {clip.get("title", "")[:60]}')
        print(f'    Duration: {clip.get("duration", "N/A")}s')
        print(f'    Component scores: {cs}')