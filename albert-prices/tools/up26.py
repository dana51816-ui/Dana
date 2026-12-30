t=open('tpl25.html').read()
def R(a,b,n=1):
    global t
    c=t.count(a);assert c>=1,('MISSING',a[:120]);t=t.replace(a,b,n)
# every price is the work's own price on albertlevi.com
R("d:'המחיר זהה לכל היצירות לפי גודל וגימור, כמו באתר'","d:'המחירים של היצירה הזאת באתר, לפי גודל וגימור'")
R("המחיר זהה לכל היצירות לפי גודל וגימור. בירוק: המחיר אחרי Collector's Rate.","המחיר הרגיל באתר לפי גודל וגימור. ביצירות בודדות המחיר שונה, ואז קובע המחיר שבעמוד היצירה. בירוק: המחיר אחרי Collector's Rate.")
R("const MINI={p:pr(120),","const MINI={p:pr(100),")
open('tpl26.html','w').write(t);print('ok')
