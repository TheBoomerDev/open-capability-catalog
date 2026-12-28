import os,re,math
t=open(os.path.join(os.path.dirname(__file__),'../tasks/carpenter/site_notes.txt')).read()
w=[int(x) for x in re.findall(r'width .*: (\d+)',t)]; h=[int(x) for x in re.findall(r'height \w+: (\d+)',t)]
W=min(w)-10;H=min(h)-5
print('outer width',W,'shelf',W-36,'side',H,'diagonal depth 330',math.hypot(H,330),'ceiling',min(h))
print('strips per sheet',(1220+3)//(330+3),'shelves per strip',(2440+3)//(W-36+3))
print('sheets plain',1+math.ceil((7-(2440+3)//(W-36+3))/6))
L=W-36;load=60*9.81;E=3000;I=330*18**3/12
print('deflection mm for 60 kg',5*(load/L)*L**4/(384*E*I),'clear compartment',(H-7*18)/6)
