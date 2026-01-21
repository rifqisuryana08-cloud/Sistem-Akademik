import requests, re, sys

URL = 'http://127.0.0.1:8000/'
try:
    r = requests.get(URL, timeout=5)
    r.raise_for_status()
except Exception as e:
    print('ERROR', e)
    sys.exit(1)
html = r.text
m = re.search(r'(<header[^>]*class="[^"]*topnav[^"]*"[^>]*>.*?</header>)', html, re.S|re.I)
with open('scripts/homepage.html', 'w', encoding='utf-8') as f:
    f.write(html)
if m:
    fragment = m.group(1)
    with open('scripts/navbar_fragment.html', 'w', encoding='utf-8') as f:
        f.write(fragment)
    print('WROTE navbar fragment to scripts/navbar_fragment.html')
else:
    print('NAVBAR NOT FOUND')
