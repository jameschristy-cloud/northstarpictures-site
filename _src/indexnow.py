#!/usr/bin/env python3
"""Run after publishing. Tells IndexNow engines (Bing and others) only which pages are new, updated or deleted.

Usage: python3 _src/indexnow.py <last-published-commit> [--dry-run]
"""
import json, pathlib, re, subprocess, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://www.northstarpictures.jp/'
KEY = 'e8e1a6170d02a37a4f503f510a8e46e5'

def git(*a):
    return subprocess.run(['git', '-C', str(ROOT), *a], check=True, capture_output=True, text=True).stdout

args = [a for a in sys.argv[1:] if a != '--dry-run']
if len(args) != 1:
    sys.exit(__doc__)
since = args[0]
locs = lambda xml: set(re.findall(r'<loc>(.*?)</loc>', xml))
now = locs(git('show', 'HEAD:sitemap.xml'))
before = locs(git('show', since + ':sitemap.xml'))
changed = {BASE + f[:-len('index.html')] for f in git('diff', '--name-only', '--no-renames', since, 'HEAD').split()
           if f.endswith('index.html')}
urls = sorted((changed & (now | before)) | (before - now) | (now - before))
if not urls or '--dry-run' in sys.argv:
    print('\n'.join(urls) or 'nothing to submit')
    sys.exit()
body = {'host': 'www.northstarpictures.jp', 'key': KEY, 'keyLocation': BASE + KEY + '.txt', 'urlList': urls}
r = urllib.request.urlopen(urllib.request.Request('https://api.indexnow.org/indexnow', json.dumps(body).encode(),
                           {'Content-Type': 'application/json; charset=utf-8'}))
print(r.status, len(urls), 'urls submitted')
