"""Exercise time, media, deep links, route changes and camera handover."""
import sys,math,time
from browse import *
base=sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else 'http://127.0.0.1:5281/'
def state():
 return page.evaluate("""()=>[document.body.dataset.view,document.querySelector('#track').value,document.querySelector('#routePlay').title,document.querySelector('#routeLocation').textContent,location.hash,document.querySelector('video')?.currentTime]""")
def ready():
 page.wait_for_function("document.body.dataset.ready==='true'",timeout=150000)
def checkframe():
 page.wait_for_function("document.querySelector('video') && !document.querySelector('video').seeking && document.querySelector('video').readyState>=2",timeout=23000)
def click(selector):
 page.locator(selector).click(timeout=60000)
def render(tag):
 checkframe();shot('film'+tag,300);print(tag,state(),flush=True)
def seek(s):
 page.locator('#track').fill(str(s))
 checkframe()
 assert abs(int(state()[1])-s)<=1,state()
try:
 size(1366,850)
 visit(base+'#photo=willow')
 click('[data-route=willow]')
 ready()
 print('start',state(),flush=True)
 page.wait_for_function("document.querySelector('video')?.currentTime>.25")
 click('#routePlay')
 assert '继续' in state()[2]
 render('D0')
 seek(796)
 assert '保安' in state()[3]
 render('D')
 size(390,844)
 render('M')
 click('#filmFit')
 render('fit')
 page.keyboard.press('Escape')
 page.locator('.view').nth(3).click()
 page.wait_for_function("document.querySelector('video').ended",timeout=5000)
 click('#routePlay')
 page.wait_for_function("document.querySelector('video').currentTime>.15&&document.querySelector('video').currentTime<2",timeout=7000)
 page.locator('.view').nth(4).click()
 ready()
 assert 'route=jun' in state()[4],state()
 seek(652)
 render('junM')
 size(919,643)
 render('junD')
 size(774,369)
 render('junL')
 size(360,689)
 render('junS')
 url=page.url
 print("deep link",url,flush=True)
 click('#showPhoto')
 ready()
 assert page.url.endswith("#photo=jun")
 page.goto(url)
 ready()
 checkframe()
 assert abs(state()[-1]-18.24)<.12 and '继续' in state()[2],state()
 if '--handover' in sys.argv:
  size(790,535)
  start=time.perf_counter()
  click('#freeWalk')
  ready()
  print('handover',time.perf_counter()-start,page.url,flush=True)
  assert 'mode=walk' in page.url and '&at=' in page.url
  shot('handover')
 print('ROUTE PASS',flush=True)
finally:
 page.close()
 p.stop()
