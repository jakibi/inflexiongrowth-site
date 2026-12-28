import sys,subprocess
from playwright.sync_api import sync_playwright
def go(times,sink):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920});g.goto('file://'+__import__("os").path.abspath("reel.html")+'');g.evaluate('ready()')
        for t in times:
            g.evaluate('async t=>{render(t);if(t>=8&&t<14)await vf.decode().catch(()=>{})}',t);sink(g.screenshot(type='jpeg',quality=93))
        b.close()
if sys.argv[1]=='still':
    n=[0]
    def w(d):open(f's{n[0]:02d}.jpg','wb').write(d);n[0]+=1
    go([float(x) for x in sys.argv[2:]],w)
else:
    i,a,z=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(f'ffmpeg -loglevel error -y -f image2pipe -c:v mjpeg -framerate 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 17 -preset veryfast -color_primaries bt709 -color_trc bt709 -colorspace bt709 part{i}_tmp.mp4'.split(),stdin=subprocess.PIPE)
    go([k/30 for k in range(a,z)],p.stdin.write);p.stdin.close();sys.exit(p.wait() or subprocess.call(['mv',f'part{i}_tmp.mp4',f'part{i}.mp4']))
