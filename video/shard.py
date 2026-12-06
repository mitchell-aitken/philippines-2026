import sys, os, subprocess, time
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__))
page, start, end, outdir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
os.makedirs(outdir, exist_ok=True)
subprocess.Popen(['python3', '-m', 'http.server', '8800'], cwd=here, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
with sync_playwright() as p:
    def launch():
        b = p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl'])
        pg = b.new_page(viewport={'width': 540, 'height': 960}, device_scale_factor=2)
        pg.goto(f'http://localhost:8800/{page}', wait_until='networkidle')
        pg.wait_for_function('window.ready===true', timeout=90000)
        return b, pg
    b, pg = launch(); n = 0
    for i in range(start, end):
        for attempt in range(5):
            try:
                pg.evaluate(f'setFrame({i/30})')
                pg.wait_for_timeout(30)
                pg.screenshot(path=f'{outdir}/f{i:04d}.jpg', type='jpeg', quality=92, timeout=45000)
                break
            except Exception as e:
                print('retry', i, attempt, str(e)[:100], flush=True)
                try: b.close()
                except Exception: pass
                b, pg = launch()
        else:
            raise SystemExit(f'frame {i} failed')
        n += 1
        if n % 25 == 0:
            b.close(); b, pg = launch()
    b.close()
print('done', start, end)
