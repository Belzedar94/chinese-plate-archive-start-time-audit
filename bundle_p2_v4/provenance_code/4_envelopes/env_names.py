import sys; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); from env_sheet import sheet,E
out=sys.argv[1]; L=[]
for a in sys.argv[2:]:
    L+=sorted(k for k,r in E.items() if (r['images_cd_pla']==a or r['images_date_o']==a) and r['images_envelope'])[:6]
print(L); sheet(L,out,cols=3,w=560,crop=.6)
