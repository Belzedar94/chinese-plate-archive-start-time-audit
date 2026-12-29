import csv
D="D:/hunter_scratch/goal_misdated_images/run6/china/"
def load(verbose=False):
    R=[]
    for o in ("Shao","Naoc","Pmo","Ynao","qdo"):
        rd=csv.reader(open(D+o+".csv",encoding="utf8")); h=[x.replace("image_","") for x in next(rd)]
        for r in rd:
            if len(r)!=len(h):
                x=len(r)-len(h)
                if verbose: print("LEN",o,len(r),len(h),r[5:22])
                # surplus commas sit inside OBJECT (col 10) or OBSERVER; try each place so that DATE_O looks like a date
                import re
                if x>0:
                    ok=False
                    for i in range(5,30):
                        rr=r[:i]+[",".join(r[i:i+x+1])]+r[i+x+1:]
                        d=dict(zip(h,rr))
                        if re.match(r"^(\d{4}-\d\d-\d\d|-999)",d["date_o"]) and d["filename"].startswith(("SH","BJ","ZT","YN","QD")) and d["cd_s"].startswith("SHAO"):
                            r=rr; ok=True; break
                    if not ok:
                        print("UNFIXED",r[5:30]); continue
                else: print("SHORT",r[:30]); continue
            R.append(dict(zip(h,r)))
    return R
