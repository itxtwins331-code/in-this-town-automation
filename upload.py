import os, json, pathlib
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES=['https://www.googleapis.com/auth/youtube.upload']
token=json.loads(os.environ['YOUTUBE_TOKEN_JSON'])
creds=Credentials.from_authorized_user_info(token,SCOPES)
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    # Persist refreshed token in the workflow workspace only; GitHub secret remains the source.
    pathlib.Path('refreshed_token.json').write_text(creds.to_json())
youtube=build('youtube','v3',credentials=creds)
meta=json.loads(pathlib.Path('output/metadata.json').read_text(encoding='utf-8'))
body={'snippet':{'title':meta['title'],'description':meta['description'],'tags':meta['tags'],'categoryId':meta['categoryId']},'status':{'privacyStatus':os.getenv('UPLOAD_PRIVACY','unlisted'),'selfDeclaredMadeForKids':False}}
request=youtube.videos().insert(part='snippet,status',body=body,media_body=MediaFileUpload('output/video.mp4',chunksize=-1,resumable=True))
response=request.execute()
print('Uploaded video ID:',response.get('id'))
