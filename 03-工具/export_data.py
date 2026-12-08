# -*- coding: utf-8 -*-
import csv, importlib.util, os
spec = importlib.util.spec_from_file_location("k", "kaoyin.py")
k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)

with open('靠音-构件表.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['中文音节','英文构件','强度','说明','例名'])
    beat={'shel':'Shelly','don':'Brandon','vid':'David','jay':'Jason','son':'Jason',
          'wayn':'Wayne','tom':'Tom','lee':'Lee/Lina','na':'Nina/Anna','may':'May','ray':'Ray',
          'young':'Young','fawn':'Fawn','joo':'Joo','chou':'Chou'}
    for syl, lst in sorted(k.FRAG.items()):
        for frag, st in lst:
            w.writerow([syl, frag or '（吞音）', st, {3:'强（首选）',2:'中',1:'弱'}[st], beat.get(frag,'')])

with open('靠音-名池.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['英文名','性别','构件拆分','音键'])
    for g,lst in (('m',k.GIVEN_M),('f',k.GIVEN_F)):
        for n, fr in lst:
            w.writerow([n,'男' if g=='m' else '女',fr.replace('|','-'),fr.replace('|','')])

with open('靠音-姓池.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['姓（拼音）','靠音写法','强度'])
    for syl, lst in sorted(k.SURN.items()):
        for v, st in lst:
            w.writerow([syl, v, st])
print('csv done', len(k.FRAG), len(k.GIVEN_M)+len(k.GIVEN_F), len(k.SURN))
