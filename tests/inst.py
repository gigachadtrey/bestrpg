import gzip,shutil,sys,os
R='/home/user/hero';src,n=sys.argv[1:3]
for f in os.listdir(src): shutil.copy(src+'/'+f,R+'/raw/world/'+f)
open(f'{R}/battle/world/{n}.binz','wb').write(gzip.compress(open(f'{src}/{n}.bin','rb').read(),9,mtime=0))
for f in os.listdir(src):
    if f.endswith(('.json','.jpg')): shutil.copy(src+'/'+f,R+'/battle/world/'+f)
print(n,os.path.getsize(f'{R}/battle/world/{n}.binz'))
