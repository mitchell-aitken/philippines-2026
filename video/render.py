import sys, os, subprocess, time
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__))
variant, mode = sys.argv[1], sys.argv[2]   # mode: sheet | full
out = os.path.join(here, 'out'); os.makedirs(out, exist_ok=True)
fd = os.path.join(out, f'frames-{variant}'); os.makedirs(fd, exist_ok=True)
N=int(os.environ.get('FRAMES','450'))
times = [i/30 for i in range(N)] if mode == 'full' else [0.2, 1.0, 2.0, 2.9, 3.7, 5.2, 7.6, 9.0, 10.5, 12.0, 13.1, 15.5]
subprocess.Popen(['python3', '-m', 'http.server', '8800'], cwd=here, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl'])
    pg = b.new_page(viewport={'width': 540, 'height': 960}, device_scale_factor=2)
    pg.on('pageerror', lambda e: print('ERR', e))
    pg.goto(f'http://localhost:8800/{os.environ.get("PAGE","map.html")}?v={variant}', wait_until='networkidle')
    pg.wait_for_function('window.ready===true', timeout=60000)
    def openpage():
        pg = b.new_page(viewport={'width': 540, 'height': 960}, device_scale_factor=2)
        pg.on('pageerror', lambda e: print('ERR', e))
        pg.goto(f'http://localhost:8800/{os.environ.get("PAGE","map.html")}?v={variant}', wait_until='networkidle')
        pg.wait_for_function('window.ready===true', timeout=90000)
        return pg
    for i, t in enumerate(times):
        for attempt in range(4):
            try:
                pg.evaluate(f'setFrame({t})')
                pg.wait_for_timeout(30 if mode == 'full' else 600)
                pg.screenshot(path=f'{fd}/f{i:04d}.jpg', type='jpeg', quality=92, timeout=90000)
                break
            except Exception as e:
                print('retry', i, attempt, str(e)[:120], flush=True)
                try: pg.close()
                except Exception: pass
                pg = openpage()
        else:
            raise SystemExit(f'frame {i} failed')
    b.close()
if mode == 'full':
    tmp = os.path.join(out, f'tmp-{variant}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{fd}/f%04d.jpg', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], check=True)
    os.rename(tmp, os.path.join(out, f'trip-map-{variant}.mp4'))
else:
    from PIL import Image
    ims = [Image.open(f'{fd}/f{i:04d}.jpg').resize((270, 480)) for i in range(len(times))]
    s = Image.new('RGB', (270*6, 480*2))
    for k, im in enumerate(ims): s.paste(im, ((k % 6)*270, (k//6)*480))
    s.save(os.path.join(out, f'sheet-{variant}.jpg'), quality=85)
import shutil; shutil.rmtree(fd)
