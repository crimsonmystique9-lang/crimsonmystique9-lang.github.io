#!/usr/bin/env python3
"""FortFlix Web App (PWA) injector. Safe to re-run; idempotent.
Adds the web app manifest, icons, service-worker registration and a small
"Open FortFlix Web App" link to every generated site page, and lists /app/ in the sitemap.
tools/build.py calls this at the end, so a release rebuild keeps the web app wired in.
Usage: python3 tools/webapp_inject.py"""
import os, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = ('<!--ff-webapp--><link rel="manifest" href="/manifest.webmanifest">'
        '<link rel="apple-touch-icon" sizes="192x192" href="/app/icons/icon-192.png">'
        '<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="FortFlix">'
        '<script src="/app/register-sw.js" defer></script><!--/ff-webapp-->')
LINK = ('<!--ff-webapp-link--><div class="ff-webapp-link" style="max-width:1100px;margin:14px auto 0;padding:0 14px;text-align:center">'
        '<a href="/app/" style="display:inline-block;padding:11px 18px;border-radius:99px;background:#26215a;border:1px solid #4a4488;'
        'color:#ece9fb;text-decoration:none;font-weight:700">📱 Open the FortFlix Web App · updates, codes &amp; Vid.me collab</a></div><!--/ff-webapp-link-->')
changed = []
for f in sorted(glob.glob(ROOT + '/*.html') + glob.glob(ROOT + '/*/index.html')):
    rel = os.path.relpath(f, ROOT)
    if rel.startswith('app' + os.sep):
        continue
    s = open(f, encoding='utf-8').read(); o = s
    if '<!--ff-webapp-->' not in s and '</head>' in s:
        s = s.replace('</head>', HEAD + '</head>', 1)
    if '<!--ff-webapp-link-->' not in s and '<main>' in s:
        s = s.replace('<main>', LINK + '<main>', 1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); changed.append(rel)
sm = ROOT + '/sitemap.xml'
if os.path.exists(sm):
    s = open(sm).read()
    if '/app/</loc>' not in s:
        s = s.replace('</urlset>', '<url><loc>https://crimsonmystique9-lang.github.io/app/</loc><priority>0.9</priority></url>\n</urlset>')
        open(sm, 'w').write(s); changed.append('sitemap.xml')
print('webapp inject:', ', '.join(changed) if changed else 'already wired')
