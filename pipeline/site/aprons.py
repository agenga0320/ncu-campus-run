section='aprons'
for ident in ['22','33','40','46']:
 if ident=='40' and w.get('dorm11Forecourt'):continue
 for c,*p in G[ident]['f']:
  k='stone'
  if c in ('B58470','C2967E','A47660','A06B52'):k='redwalk'
  elif c in ('A69C8B','A49B8C','AAA291'):k='side'
  elif c in ('97B87A',):k='lawn'
  elif c in ('D3C2AB','D6C5AF','D9C8B1','C6BBAB','BEB5A7','C9BFAC','CEC4B1','C9B9A8'):k='pale'
  elif c in ('8F8273','B4AA9E','998C7E','998D80'):k='block'
  face(k,p,'D6D0C4' if c in ('8F8273','998C7E','D3C2AB')else W)

if w.get('dorm11Forecourt'):run('court11.py')
