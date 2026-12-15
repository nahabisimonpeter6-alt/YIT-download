import json, re, shutil, subprocess, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, quote

PORT = 5077
slot = threading.Lock()

def valid(url):
    if not isinstance(url,str) or len(url)>2048 or re.search(r'[\s\\\x00-\x1f]',url):
        return False
    try:
        u = urlsplit(url)
    except ValueError:
        return False
    if u.scheme != 'https' or u.netloc.lower()!=u.hostname:
        return False
    h,p=u.hostname,u.path
    if h in ('www.youtube.com','youtube.com','m.youtube.com','music.youtube.com'):
        return (p=='/watch' and bool(re.fullmatch(r'[\w-]{11}',parse_qs(u.query).get('v',[''])[0]))) or bool(re.fullmatch(r'/(shorts|embed)/[\w-]{11}/?',p))
    if h=='youtu.be':
        return bool(re.fullmatch(r'/[\w-]{11}/?',p))
    if h in ('instagram.com','www.instagram.com'):
        return bool(re.fullmatch(r'/(reels?|p|tv)/[\w-]+/?',p))
    if h in ('vm.tiktok.com','vt.tiktok.com'):
        return bool(re.fullmatch(r'/[\w-]+/?',p))
    return h in ('tiktok.com','www.tiktok.com','m.tiktok.com') and bool(re.fullmatch(r'/(@[\w.-]+/video/\d+|t/[\w-]+)/?',p))

def download(url,mode,folder):
    args=['yt-dlp','--ignore-config','--js-runtimes','node','--no-playlist','--playlist-items','1',
          '--match-filter','!is_live','--socket-timeout','20','--retries','2',
          '--max-filesize','500M','--no-progress','--restrict-filenames',
          '-o',str(folder/'%(title).85s-%(id).30s.%(ext)s')]
    if mode=='mp3':
        args+=['-f','ba/b','-x','--audio-format','mp3','--audio-quality','192K']
    else:
        cap='' if mode=='best' else '[height<=?'+mode+']'
        args+=['-f',f'bv{cap}+ba/b{cap}/bv{cap}','-S','vcodec:h264,acodec:aac',
               '--merge-output-format','mp4','--recode-video','mp4']
    result=subprocess.run(args+['--',url],capture_output=True,timeout=900)
    ext='mp3' if mode=='mp3' else 'mp4'
    files=list(folder.glob('*.'+ext))
    if result.returncode or not files:
        print("YIT ERROR:", result.stderr.decode(errors="replace")[-2000:], result.stdout.decode(errors="replace")[-500:], flush=True)
        raise ValueError('Could not fetch this video. Try Best quality or another public video. Sign-in, live streams, size limits or platform restrictions may prevent downloading.')
    return files[0]

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data,kind='text/plain; charset=utf-8'):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path!='/':
            return self.reply(404,b'Unknown page')
        self.reply(200,Path(__file__).with_name('index.html').read_bytes(),'text/html; charset=utf-8')

    def do_POST(self):
        host=self.headers.get('Host','')
        if (self.path!='/download' or host not in ('localhost:5077','127.0.0.1:5077')
            or self.headers.get('Origin')!='http://'+host or self.headers.get('Content-Type')!='application/json'):
            return self.reply(403,b'Open the local YIT page and try again.')
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: raise ValueError
            data=json.loads(self.rfile.read(n))
            url,mode=data['url'],data['mode']
            if not valid(url) or mode not in ('best','720','1080','mp3'): raise ValueError
        except (ValueError,KeyError,TypeError):
            return self.reply(400,b'Paste an HTTPS video link from YouTube, Instagram or TikTok.')
        if not slot.acquire(False):
            return self.reply(429,b'Another download is running. Please wait.')
        try:
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    path=download(url,mode,Path(tmp))
                except ValueError as error:
                    return self.reply(422,str(error).encode())
                except (OSError,subprocess.TimeoutExpired):
                    return self.reply(503,b'Download timed out or a tool is missing. Run bash run.sh --update.')
                self.send_response(200)
                self.send_header('Content-Type','audio/mpeg' if mode=='mp3' else 'video/mp4')
                self.send_header('Content-Disposition',"attachment; filename*=UTF-8''"+quote(path.name))
                self.send_header('Content-Length',str(path.stat().st_size))
                self.send_header('Cache-Control','no-store')
                self.end_headers()
                with path.open('rb') as stream:
                    shutil.copyfileobj(stream,self.wfile)
        finally:
            slot.release()

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
    print('Open http://127.0.0.1:5077  |  Ctrl+C to stop',flush=True)
    server.serve_forever()
