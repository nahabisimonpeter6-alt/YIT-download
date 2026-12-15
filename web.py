import os, time, tempfile
from collections import deque
from pathlib import Path
from flask import Flask,request,send_file
from server import valid,download,slot,subprocess
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=8192
origin=os.environ['FRONTEND_ORIGIN'].rstrip('/')
if not origin.startswith('https://'):
    raise RuntimeError('Set HTTPS FRONTEND_ORIGIN')
starts=deque(maxlen=10)

@app.after_request
def cors(response):
    if request.headers.get('Origin')==origin:
        response.headers.update({'Access-Control-Allow-Origin':origin,'Vary':'Origin',
            'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type',
            'Access-Control-Expose-Headers':'Content-Disposition','Cache-Control':'no-store'})
    return response

@app.get('/health')
def health():
    return {'ok':True,'access':'public'}

@app.post('/download')
def process():
    if request.headers.get('Origin')!=origin:
        return 'Unexpected website address.',403
    data=request.get_json(silent=True)
    if not isinstance(data,dict) or not valid(data.get('url')) or data.get('mode') not in ('best','720','1080','mp3'):
        return 'Paste a supported public video link.',400
    if not slot.acquire(False):
        return 'Busy. Try again shortly.',429
    try:
        now=time.monotonic()
        if len(starts)==starts.maxlen and now-starts[0]<60:
            return 'Download limit reached. Try again in one minute.',429,{'Retry-After':'60'}
        starts.append(now)
        with tempfile.TemporaryDirectory() as tmp:
            path=download(data['url'],data['mode'],Path(tmp))
            # Linux keeps the open file readable after temporary directory cleanup.
            return send_file(path,as_attachment=True,download_name=path.name,conditional=False)
    except ValueError as exc:
        return str(exc),422
    except (OSError,subprocess.TimeoutExpired):
        return 'Processing failed or timed out.',503
    finally:
        slot.release()
