s=open('/mnt/user-data/outputs/levora.html').read()
head='<link rel="manifest" href="manifest.json"><link rel="apple-touch-icon" href="icon-192.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes">'
assert s.count('</head>')==1 and s.count('</body>')==1
s=s.replace('</head>',head+'</head>')
s=s.replace('</body>',"<script>if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'||location.hostname==='127.0.0.1'))addEventListener('load',()=>navigator.serviceWorker.register('./sw.js').then(()=>navigator.serviceWorker.ready).then(()=>pwaInit()).catch(e=>{PW.sw='فشل التسجيل: '+(e.message||e);render()}))</script></body>")
open('/mnt/user-data/outputs/pwa/index.html','w').write(s);print('bundle built',len(s))
