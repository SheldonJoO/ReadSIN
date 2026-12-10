# -*- coding: utf-8 -*-
"""生成睿音模拟器：V0.3 骨架 + 缺口补写候选 + 靠音三表"""
import csv, json, re, importlib.util, sys

INIT = {'b':'b','p':'p','m':'m','f':'f','d':'d','t':'t','n':'n','l':'l',
        'g':'g','k':'k','h':'h',
        'j':'jee','q':'chee','x':'shee','zh':'jir','ch':'chir','sh':'shir',
        'r':'rir','z':'dz','c':'ts','s':'s'}

FIN = {'a':'ah','o':'aw','e':'uh','i':'ee','u':'oo','v':'yu',
       'ai':'eye','ei':'ey','ao':'ow','ou':'oh',
       'ia':'yah','ie':'yeh','ua':'wah','uo':'waw','ve':'yueh','ue':'yueh',
       'iao':'yow','iu':'yo','uai':'why','ui':'way',
       'an':'an','en':'un','ian':'yen','uan':'wan','van':'yuen',
       'ang':'ahng','eng':'uhng','iang':'yahng','uang':'wahng',
       'ing':'eeng','ong':'ohng','iong':'yohng','vn':'yun'}

ZFULL = {'a':'ah','o':'aw','e':'uh','ai':'eye','ei':'ey','ao':'ow','ou':'oh',
        'an':'an','en':'un','ang':'ahng','eng':'uhng','er':'ur','ê':'eh',
        'yi':'ee','ya':'yah','ye':'yeh','yao':'yow','you':'yo','yan':'yen',
        'yang':'yahng','ying':'eeng','yong':'yohng','yu':'yu','yue':'yueh',
        'yuan':'yuen','yun':'yun',
        'wu':'oo','wa':'wah','wo':'waw','wai':'why','wei':'way','wan':'wan',
        'wang':'wahng','weng':'wong','wen':'oon','yin':'een'}

ZERO = {'a':'ah','o':'aw','e':'uh','ai':'eye','ei':'ey','ao':'ow','ou':'oh',
        'an':'an','en':'un','ang':'ahng','eng':'uhng','er':'er',
        'i':'ee','ia':'yah','ie':'yeh','iao':'yow','iu':'yo','ian':'yen',
        'iang':'yahng','ing':'eeng','iong':'yohng',
        'u':'oo','ua':'wah','uo':'waw','uai':'why','ui':'way','uan':'wan',
        'uang':'wahng','ong':'wong','v':'yu','ve':'yueh','van':'yuen','vn':'yun'}

# 声母里能跟 ün / üe 的
PAL = set('j q x y')

def split_py(py):
    """拼音 → (声母, 韵母)；韵母统一用 v 表 ü"""
    py = py.replace('ü','v')
    for ini in ('zh','ch','sh'):
        if py.startswith(ini) and len(py) > 2: return ini, py[2:]
    if len(py) > 1 and py[0] in 'bpmfdtnlgkhjqxrzcs':
        return py[0], py[1:]
    return '', py

def candidates(py):
    ini, fin = split_py(py)
    out = []
    # 空韵（V0.7：第 1 项，ih 升主选；旧 uh/ir 形留作备选）
    if fin == 'i' and ini in ('z','c','s'):
        base = INIT[ini] + 'uh'
        return [{'v':INIT[ini]+'ih','gap':False},{'v':base,'gap':True}]
    if fin == 'i' and ini in ('zh','ch','sh','r'):
        base = INIT[ini] + 'ir'
        return [{'v':INIT[ini]+'ih','gap':False},{'v':base,'gap':True}]
    # ün（jun/qun/xun/yun）
    if fin == 'un' and ini in PAL:
        fin = 'vn'
    if fin == 'ue' and ini in PAL:
        fin = 've'
    if fin == 'u' and ini in PAL:
        fin = 'v'

    if ini == '':
        if py in ZFULL:
            v = ZFULL[py]
            # V0.7：第 2 项，er/yin/wen/weng 的备选案已升主选（ZFULL 即新主选），旧主选留作备选
            alt = {'er':'er','ying':'eeng','yin':'in','wen':'wun','weng':'wuhng',
                   'yi':'ee'}.get(py)
            r = [{'v':v,'gap':False}]
            if alt and alt != v: r.append({'v':alt,'gap':True})
            return r
        return [{'v':'?'+py,'gap':True}]

    # 缺口韵母 -in/-un（V0.7：第 2 项，备选案 -een/-oon 升主选；旧主选留作备选）
    if fin == 'in':
        v1 = INIT[ini] + 'in'
        v2 = INIT[ini].rstrip('e') + 'een' if ini in ('j','q','x') else INIT[ini]+'een'
        return [{'v':v2,'gap':False},{'v':v1,'gap':True}]
    if fin == 'un':
        v1 = INIT[ini] + 'un'
        v2 = INIT[ini].rstrip('e') + 'oon' if ini in ('j','q','x') else INIT[ini]+'oon'
        return [{'v':v2,'gap':False},{'v':v1,'gap':True}]
    if fin == 'er':
        return [{'v':INIT[ini]+'ur','gap':False},{'v':INIT[ini]+'er','gap':True}]
    if fin == 'e' and ini in ('',):
        return [{'v':'eh','gap':True}]
    if fin == 'ueng':
        return [{'v':INIT[ini]+'uhng','gap':True},{'v':INIT[ini]+'ong','gap':True}]

    if fin not in FIN:
        return [{'v':INIT[ini]+'?'+fin,'gap':True}]

    v = INIT[ini] + FIN[fin]
    # V0.6 边界规则（2026-12-08，用户实测 lyo-duh-hwah 读不出来）：
    # 机械拼合在裸辅音声母后接 y/w 开头韵母时，会拼出英文词首不存在的簇。
    # R1：声母 l 后，y 开头韵母的 y 改拼 i（ly- 在英文词首不存在；ny-/by-/my-/dy-/ty-/gy-/ky-/hy- 本来就有，如 nylon/by/myth/dye/typhoon/gym/Kyoto/Hugh，不动）。
    #     lia→liah、lian→lien、liang→liahng、liao→liaow、lie→lieh、liu→lio、lv→liu、lve→liueh。
    # R2：声母 h/l/n 后，w 开头韵母前插 oo（hw-/lw-/nw- 在英文词首不存在；sw-/gw-/kw-/dw-/tw- 本来就有，如 swan/Gwen/Kwan/dwarf/twin，不动）。
    #     hua→hoowah、huai→hoowhy、huan→hoowan、huang→hoowahng、hui→hooway、huo→hoowaw、
    #     luan→loowan、luo→loowaw、nuan→noowan、nuo→noowaw。
    # 任务原案两处笔误已按规则正：lian 应为 lien（非 lian）、huai 应为 hoowhy（非 hoowy）、luan 应为 loowan（非 looan）。
    if ini == 'l' and FIN[fin].startswith('y'):
        v = 'l' + 'i' + FIN[fin][1:]
    elif ini in ('h', 'l', 'n') and FIN[fin].startswith('w'):
        v = INIT[ini] + 'oo' + FIN[fin]
    cands = [{'v':v,'gap':False}]
    if fin == 'ai':
        cands.append({'v':INIT[ini]+'ay','gap':True})
    if fin == 'ing':
        cands.append({'v':INIT[ini]+'eng','gap':True})
    return cands

def main():
    import os
    root = os.path.dirname(os.path.abspath(__file__))
    # 发布树布局：脚本在 03-工具/，数据在 02-数据表/；工作区平铺布局：全字表与脚本同目录。
    data_dir = os.path.join(root, '..', '02-数据表')
    chart = None
    for cand in ('睿音-全字表-V0.7.csv', '睿音-全字表-V0.6.csv', '睿音-全字表-V0.3.csv'):
        if os.path.exists(os.path.join(data_dir, cand)):
            chart = cand; break
    if chart is None:
        data_dir = root
        for cand in ('睿音-全字表-V0.7.csv', '睿音-全字表-V0.6.csv', '睿音-全字表-V0.3.csv'):
            if os.path.exists(os.path.join(data_dir, cand)):
                chart = cand; break
    # 字表
    chars, syls = {}, {}
    with open(os.path.join(data_dir, chart), encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            ch = row['汉字']
            if len(ch) != 1: continue
            chars[ch] = row['拼音']
    from pypinyin import pinyin, Style
    data_ch = {}
    for ch in chars:
        p = pinyin(ch, style=Style.TONE3, errors='ignore')
        if not p or not p[0]: continue
        a = p[0][0]
        m = re.match(r'([a-zü]+)(\d)?', a)
        if not m: continue
        data_ch[ch] = m.group(1) + '|' + (m.group(2) or '5')
        base = m.group(1)
        syls.setdefault(base, None)

    # 音节候选
    data_syl = {s: candidates(s) for s in sorted(syls)}

    # 靠音三表
    spec = importlib.util.spec_from_file_location('k', root + '/kaoyin.py')
    k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)
    pool = {}
    for g, lst in (('m', k.GIVEN_M), ('f', k.GIVEN_F)):
        for n, fr in lst:
            key = fr.replace('|', '').lower()
            pool.setdefault(key, []).append([g, n, fr])
    kao = {
        'frag': {s: [[f, w] for f, w in lst] for s, lst in k.FRAG.items()},
        'surn': {s: [[v, w] for v, w in lst] for s, lst in k.SURN.items()},
        'pool': pool,
    }

    data = {'ch': data_ch, 'syl': data_syl, 'kao': kao}
    blob = json.dumps(data, ensure_ascii=False, separators=(',',':'))

    tpl = open(root + '/_sim_template.html', encoding='utf-8').read()
    out = tpl.replace('/*__DATA__*/', 'const DATA=' + blob + ';')
    open(root + '/睿音-模拟器.html', 'w', encoding='utf-8').write(out)
    print('chars', len(data_ch), 'syllables', len(data_syl), 'size', len(out)//1024, 'KB')
    # 抽查
    for name in ['张伟','徐薇','小丽','雪莉','白泽','北京','上海']:
        print(name, '-'.join(v[0]['v'] for v in
              [data_syl[data_ch[c].split('|')[0]] for c in name]))

main()
