from photo_pose import *
a,b='636136145225989','817456283232810'
for n,pa,pb in(('statue top',(141,128),(911,717-512)),('plinth top',(137,155),(911,734-512)),('plinth foot',(134,234),(911,757-512))):
    P=tri([(a,pa[0]/1024,pa[1]/512),(b,pb[0]/1024,pb[1]/512)]); print(n,P.round(1),[tuple(round(z,3) for z in project(M[k],P)) for k in(a,b)])
print('cams',C(M[a]).round(1),C(M[b]).round(1))
