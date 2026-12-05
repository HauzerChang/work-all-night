exec(open("/tmp/s4w/scr/v_r1.py").read())
h=ch("hair_main"); h["anchor2"][0]={"bone":"chest","pts":[p for p in P("hair_main|rest_torso") if p[1]>=216],"s_scale":160,"strength":0.9}

c["chains"].append({"slot":"earrings","anchor_bone":"earrings","bones":[],"line":[[300,400],[300,401]],"s_scale":100,"levels":[],"rot":[],"phase":[],"grid":6,"anchor2":[{"bone":"head","pts":P("head|earrings"),"s_scale":15.0,"strength":1.0}],"_note356":"chunk356:head 右緣 x=318 框裁蓋 earrings → earrings 該緣綁 head"})
