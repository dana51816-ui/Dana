t=open('tpl23.html').read()
def R(a,b,n=1):
    global t
    c=t.count(a);assert c>=1,('MISSING',a[:120]);t=t.replace(a,b,n)
# prices the store does not list (kept from the previous list, or the standard price filled in) carry a small mark
R("ART.forEach(a=>{a.id=a.id||a.k.replace(/[^a-z0-9]+/g,'-');","ART.forEach(a=>{a.id=a.id||a.k.replace(/[^a-z0-9]+/g,'-');a._m=new Set([...(a.keep||[]),...(a.fl||[])]);")
R("""return `<button type="button" class="${c.w?'w':''}" aria-pressed""","""return `<button type="button" class="${c.w?'w':''}${cur._m.has(f+'|'+s+'|'+fr)?' nm':''}" aria-pressed""")
R("""<p class="legend"><i></i>מחיר חריג באתר. בודקים לפני שאומרים ללקוח</p>`:''}`;""","""<p class="legend"><i></i>מחיר חריג באתר. בודקים לפני שאומרים ללקוח</p>`:''}${ss.some(s=>cols.some(fr=>cur._m.has(f+'|'+s+'|'+fr)))?`<p class="legend nml"><b>°</b>לא מופיע באתר. מחיר רגיל לגודל ולגימור, כדאי לאשר מול אלברט</p>`:''}`;""")
R("""<h2 class="dtitle">${esc(a.n)}</h2>""","""<h2 class="dtitle">${esc(a.n)}</h2>${a.nosite&&Object.keys(a.f).length?`<p class="dsub nosite">היצירה לא מופיעה באתר. מחירי ההדפסים הם המחירים הרגילים לפי גודל.</p>`:''}""")
css=r"""
/* ===================== v10: prices not on the store ===================== */
.pmr button.nm{position:relative}
.pmr button.nm::after{content:"°";position:absolute;top:6px;inset-inline-end:8px;font-family:var(--body);font-size:.85rem;color:var(--bronze);line-height:1}
.legend.nml b{color:var(--bronze);font-weight:600;font-size:1rem;margin-inline-end:4px}
.dsub.nosite{color:var(--bronze);margin-top:6px}
"""
R("</style>",css+"</style>")
open('tpl24.html','w').write(t);print('ok')
