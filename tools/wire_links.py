"""Point the design's placeholder href="#" links at real pages. Run from the repo root."""
import re, glob
DEMO, AN = 'book-a-demo.html', 'analytics.html'
MAP = [  # (link text prefix, destination) — first match wins
 ('Book a Demo', DEMO), ('Talk to our team', DEMO), ('Contact sales', DEMO), ('Contact', DEMO),
 ('Start 14-day free trial', DEMO), ('{{ p.cta }}', DEMO),
 ('Explore the data', AN), ('Feedback Intelligence', AN), ('How It Works', 'index.html#platform'),
 ('Customer Experience', AN+'#event-detection'), ('Customer Feedback', AN+'#sentiment-analysis'),
 ('Market Research', AN+'#topic-analysis'), ('Marketing Intelligence', AN+'#insights-reports'),
 ('Product Intelligence', AN+'#topic-analysis'), ('Reputation Management', AN+'#event-detection'),
 ('Data Sources', 'index.html#integrations'), ('Integrations', 'index.html#integrations'),
 ('Explore all integrations', 'index.html#integrations'), ('SSO &amp; Connectors', 'index.html#integrations'),
 ('Unified Inbox', 'index.html#inbox'), ('About SentimentOS', 'about.html'),
 ('Legal', 'terms.html'), ('Cookies', 'privacy.html#cookies'),
 ('Blog', 'resources.html#blog'), ('Documentation', 'resources.html#docs'), ('Help Center', 'resources.html#help'),
 ('Forgot password?', 'mailto:support@sentimentos.io?subject=Password%20reset'),
]
SOCIAL = {'M17.8 3h3.1': ('https://x.com', 'SentimentOS on X'), 'M20.4 2H3.6': ('https://www.linkedin.com', 'SentimentOS on LinkedIn'),
          'M23 7.2a3': ('https://www.youtube.com', 'SentimentOS on YouTube')}
for f in glob.glob('site/*.html'):
    if f.endswith('dashboard.html'): continue  # in-app links inside a non-interactive preview frame
    s = open(f, encoding='utf-8').read(); left = []
    def fix(m):
        head, tail, inner = m.group(1), m.group(2), m.group(3)
        text = re.sub(r'<[^>]+>', '', inner).strip()
        for k, v in MAP:
            if text.startswith(k): return '<a %shref="%s"%s>%s</a>' % (head, v, tail, inner)
        for k, (url, label) in SOCIAL.items():
            if k in inner: return '<a %shref="%s" target="_blank" rel="noopener" aria-label="%s"%s>%s</a>' % (head, url, label, tail, inner)
        left.append(text[:40]); return m.group(0)
    s = re.sub(r'<a ([^>]*?)href="#"([^>]*)>(.*?)</a>', fix, s, flags=re.S)
    open(f, 'w', encoding='utf-8').write(s)
    print(f, 'unmapped:', left)
