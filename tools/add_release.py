#!/usr/bin/env python3
"""Add (or replace) a release at the top of data/releases.json. Builds are hosted on Google Drive.
Usage: python3 tools/add_release.py --tag v20.0 --name "FortFlix.io v20.0" --body-file notes.md --apk URL --win URL --ios URL [--date ISO]"""
import json, os, sys, datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=os.path.join(ROOT,'data','releases.json')
a=sys.argv[1:]
def arg(k,d=None): return a[a.index(k)+1] if k in a else d
tag=arg('--tag'); assert tag and tag.startswith('v'), 'need --tag vX.Y'
body=open(arg('--body-file')).read() if arg('--body-file') else ''
v=tag
rel={'tag':tag,'name':arg('--name','FortFlix.io '+tag),'date':arg('--date',datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')),'body':body,
     'assets':{f'FortFlix-io-{v}.apk':arg('--apk'),f'FortFlix-io-Windows-{v}.zip':arg('--win'),f'FortFlix-io-iOS-Web-{v}.zip':arg('--ios')}}
assert all(rel['assets'].values()), 'need --apk --win --ios links'
r=json.load(open(P)) if os.path.exists(P) else []
r=[x for x in r if x.get('tag')!=tag]; r.insert(0,rel)
json.dump(r,open(P,'w'),indent=1); print('releases.json:',len(r),'newest',tag)
