from collections import*
s=lambda c:{p for p,k in Counter((x+i,y+j)for x,y in c for i in(-1,0,1)for j in(-1,0,1)).items()if k==3 or p in c and k==4}
