from server import *
import functools, http.server
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','testsrc2=size=320x240','-f','lavfi','-i','sine','-t','1','-c:v','libx264','-c:a','aac',str(root/'test.mp4')],check=True)
    srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=d))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    for mode in ['best','720','1080','mp3']:
        folder=root/mode
        folder.mkdir()
        f=download('http://127.0.0.1:%d/test.mp4'%srv.server_port,mode,folder)
        print(mode,subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name','-of','csv=p=0',str(f)]))
    srv.shutdown()
for u in ['https://youtu.be/abcdefghijk','https://www.instagram.com/reel/abc123/','https://www.tiktok.com/@me/video/123','https://vm.tiktok.com/abc/']:
    assert valid(u)
for u in ['https://youtube.com.example.org/watch?v=abcdefghijk','file:///etc/passwd','https://localhost','https://www.instagram.com@evil.com/p/abc/']:
    assert not valid(u)
