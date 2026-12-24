import json, re, sys, base64, gzip, os, hashlib
src, out = sys.argv[1], sys.argv[2]
NAMES = {
 'SentimentOS Home.dc.html':'index.html','SentimentOS Analytics.dc.html':'analytics.html',
 'SentimentOS Pricing.dc.html':'pricing.html','SentimentOS About.dc.html':'about.html',
 'SentimentOS Book a Demo v2.dc.html':'book-a-demo.html','SentimentOS Sign In.dc.html':'sign-in.html',
 'SentimentOS Terms.dc.html':'terms.html','SentimentOS Privacy.dc.html':'privacy.html',
 'SentimentOS Dashboard.dc.html':'dashboard.html'}
EXTNAME = {'https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js':'js/react-18.3.1.production.min.js',
 'https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js':'js/react-dom-18.3.1.production.min.js',
 'packed-file:support.js':'js/dc-runtime.js'}
os.makedirs(out+'/assets/js', exist_ok=True); os.makedirs(out+'/assets/fonts', exist_ok=True)
written = {}  # sha -> path
fontcount = [0]
def bundle(html):
    def block(t):
        return re.search(r'<script type="__bundler/%s">\n?(.*?)\n?\s*</script>' % re.escape(t), html, re.S).group(1)
    manifest = json.loads(block('manifest')); ext = json.loads(block('ext_resources'))
    template = json.loads(block('template'))
    texts = {m.group(1): m.group(2) for m in re.finditer(r'<script type="__bundler/text" id="__bundler_text_(\d+)">(.*?)</script>', html, re.S)}
    shared = {m.group(1): m.group(2) for m in re.finditer(r'<script type="__bundler/shared" id="([0-9a-f-]+)">(.*?)</script>', html, re.S)}
    linked = {m.group(1): json.loads(m.group(2)) for m in re.finditer(r'<script type="__bundler/linked" data-page="([^"]+)">(.*?)</script>', html, re.S)}
    first = re.search(r'data-packed-page=\\"([^\\]+)\\"', block('template')).group(1)
    pages = {first: {'assets': list(manifest), 'ext': ext, 'template': template, 'order': json.loads(block('page_order')), 'raw': True}}
    pages.update(linked)
    for name, p in pages.items():
        tpl = p['template']
        if not p.get('raw'): tpl = re.sub(r'\x00(\d+)\x00', lambda m: json.loads(texts[m.group(1)]), tpl)
        extmap = {e['uuid']: e['id'] for e in p['ext']}
        paths = {}
        for aid in p['assets']:
            a = json.loads(shared[aid]) if aid in shared else manifest[aid]
            data = base64.b64decode(a['data'])
            if a.get('compressed'): data = gzip.decompress(data)
            if aid in (p.get('order') or []):
                inner = data.decode()
                bundle(inner)  # nested page
                pname = re.search(r'data-packed-page=\\"([^\\]+)\\"', inner).group(1)
                paths[aid] = ('PAGE', NAMES[pname]); continue
            sha = hashlib.sha1(data).hexdigest()
            if sha not in written:
                if aid in extmap: fn = 'assets/'+EXTNAME[extmap[aid]]
                elif a['mime']=='font/woff2': fontcount[0]+=1; fn = 'assets/fonts/font-%02d.woff2'%fontcount[0]
                else: raise Exception('unknown asset '+a['mime'])
                open(out+'/'+fn,'wb').write(data); written[sha]=fn
            paths[aid] = written[sha]
        for aid, fn in paths.items():
            if isinstance(fn, tuple): tpl = tpl.replace('about:blank#'+aid, fn[1])
            else: tpl = tpl.replace(aid, fn)
        res = {e['id']: paths[e['uuid']] for e in p['ext'] if e['uuid'] in paths}
        # drop packed-page shim + lifecycle steps (only needed inside the bundler)
        tpl = re.sub(r'<script data-packed-page="[^"]*">.*?</script>', '', tpl, count=1, flags=re.S)
        tpl = re.sub(r'<script data-packed-step="">.*?</script>', '', tpl, flags=re.S)
        tpl = re.sub(r'(<head[^>]*>)', lambda m: m.group(1)+'<script>window.__resources = %s;</script>' % json.dumps(res), tpl, count=1)
        for k, v in NAMES.items(): tpl = tpl.replace(k, v)
        open(out+'/'+NAMES[name], 'w', encoding='utf-8').write(tpl)
        print('PAGE', NAMES[name], len(tpl))
bundle(open(src, encoding='utf-8').read())
