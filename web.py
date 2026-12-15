import os, secrets, tempfile
from pathlib import Path
from flask import Flask,request,send_file
from server import valid,download,slot,subprocess
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=8192
origin=os.environ['FRONTEND_ORIGIN'].rstrip('/')
key=os.environ['DOWNLOAD_KEY']
if not origin.startswith('https://') or len(key)<24 or not key.isascii():
    raise RuntimeError('Set HTTPS FRONTEND_ORIGIN and a random ASCII DOWNLOAD_KEY of at least 24 characters')

@app.after_request
def cors(response):
    if request.headers.get('Origin')==origin:
        response.headers.update({'Access-Control-Allow-Origin':origin,'Vary':'Origin',
            'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Authorization, Content-Type',
            'Access-Control-Expose-Headers':'Content-Disposition','Cache-Control':'no-store'})
    return response

@app.get('/health')
def health():
    return {'ok':True}

@app.post('/download')
def process():
    if request.headers.get('Origin')!=origin or not secrets.compare_digest(request.headers.get('Authorization','').encode(),('Bearer '+key).encode()):
        return 'Check your access key and site address.',403
    data=request.get_json(silent=True)
    if not isinstance(data,dict) or not valid(data.get('url')) or data.get('mode') not in ('best','720','1080','mp3'):
        return 'Paste a supported public video link.',400
    if not slot.acquire(False):
        return 'Busy. Try again shortly.',429
    try:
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
