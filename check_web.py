import os
os.environ.update(FRONTEND_ORIGIN='https://test.example',DOWNLOAD_KEY='a'*32)
import web
c=web.app.test_client()
h={'Origin':web.origin}
assert c.get('/health').json['ok']
assert c.options('/download',headers=h).headers['Access-Control-Allow-Origin']==web.origin
assert c.post('/download',headers=h).status_code==403
h['Authorization']='Bearer '+web.key
assert c.post('/download',headers=h,json={}).status_code==400
def fixture(url,mode,folder):
    f=folder/'clip.mp4'
    f.write_bytes(b'local test')
    return f
web.download=fixture
r=c.post('/download',headers=h,json={'url':'https://youtu.be/abcdefghijk','mode':'best'})
assert r.data==b'local test' and r.headers['Access-Control-Allow-Origin']==web.origin
print('Web checks passed')
