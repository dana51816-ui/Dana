t=open('tpl24.html').read()
def R(a,b,n=1):
    global t
    c=t.count(a);assert c>=1,('MISSING',a[:120]);t=t.replace(a,b,n)
# back to US dollars, as on albertlevi.com; Canadian dollars stay one tap away in settings
R("me:'',cur:'CAD',fx:1.4235},L.S||{});","me:'',cur:'USD',fx:1.4235},L.S||{});\nif((L.CURV|0)<2)S.cur='USD'; // 30 Dec 2026: the guide shows US dollars again on every phone, once")
R("JSON.stringify({S,ORIG,OS,OSV,TOURV,TOURIDS,tour,pkg,PCUR:CUR,SALES})","JSON.stringify({S,ORIG,OS,OSV,TOURV,TOURIDS,tour,pkg,PCUR:CUR,CURV:2,SALES})")
R("[['CAD','דולר קנדי (CAD)'],['USD','דולר אמריקאי (USD)']]","[['USD','דולר אמריקאי (USD)'],['CAD','דולר קנדי (CAD)']]")
open('tpl25.html','w').write(t);print('ok')
