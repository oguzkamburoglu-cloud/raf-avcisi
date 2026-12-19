import sys
s=open(sys.argv[1]).read()
if not s.lstrip().lower().startswith("<!doctype"):
  s='<!doctype html>\n<html lang="tr"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">\n'+s
i=s.rfind("})();\n</script>")
hook='window.__g={get S(){return S},get CK(){return CK},ckStep,ckStEl,dayKey,wkKey,tapItem,tapShelf,openWheel,runIntro,startMusic,render,newGame,front,findMove,hintMove,showStart,openMap,openMarket,ckStart,ckLevel,win,flashCombo,levelSpec,buildKind,THEMES};\n'
open(sys.argv[2],'w').write(s[:i]+hook+s[i:])
