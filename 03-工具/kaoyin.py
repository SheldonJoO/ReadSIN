# -*- coding: utf-8 -*-
"""睿音 · 靠音层（L3）候选生成器
用法： python kaoyin.py 张伟          # 姓+名
      python kaoyin.py 大伟 -x zhang  # 指定姓（用拼音音节）
"""
import sys, csv, itertools, os

# ---- 构件表：中文音节 -> (英文构件, 强度1-3) ----
FRAG = {
 'xian':[('shel',3)], 'dong':[('don',3),('dun',2)], 'da':[('da',3)],
 'de':[('de',2)],  # V0.6：德的构件（Devon/Derek 的 de，读 duh）；此前未收录导致刘德华拼不出名
 'wei':[('vid',3),('wayn',2),('vic',2),('way',1),('viv',1)],
 'jie':[('jay',3)], 'sen':[('son',3)], 'tang':[('tom',3)],
 'mu':[('',3)], 'li':[('lee',3),('li',3),('ly',2),('ley',2)],
 'xiao':[('sho',1),('shel',1)], 'xue':[('shir',1),('shoo',1)],
 'na':[('na',3)], 'an':[('an',3),('ann',2)], 'mei':[('may',3)],
 'xiu':[('soo',3),('sue',3)], 'lin':[('lin',3),('lyn',2)],
 'ling':[('lyn',2)], 'hua':[('wa',2)], 'wen':[('wen',2),('win',2)],
 'jun':[('jun',3)], 'ming':[('min',2)], 'min':[('min',3)],
 'kai':[('kai',3),('kay',3)], 'lei':[('ray',3),('lay',2)],
 'hao':[('how',3)], 'yang':[('young',2)], 'fang':[('fawn',2)],
 'yu':[('yu',3)], 'ting':[('tee',2),('tin',2)], 'zhen':[('jen',3)],
 'jing':[('jen',2),('jin',2)], 'xin':[('sin',2)], 'yan':[('an',1)],
 'rong':[('ron',2)], 'ping':[('pin',2)], 'bo':[('bo',2)],
 'tao':[('to',2)], 'long':[('lon',2)], 'qi':[('chi',1)],
 'mai':[('my',2)], 'lu':[('lu',2)], 'liu':[('lu',2)],
 'shen':[('shen',2)], 'shu':[('soo',1)],
 'yuan':[('an',2)], 'ruo':[('ro',2)], 'xuan':[('shan',2),('shawn',2)],
 'zi':[('zu',2)], 'rui':[('ri',2)], 'juan':[('nie',1)],
}

# ---- 姓池：中文姓音节 -> (靠音写法, 强度) ----
SURN = {
 'li':[('Lee',3),('Li',2)], 'wang':[('Wong',3),('Wang',2)],
 'zhang':[('Jang',3),('Zhang',1)], 'liu':[('Loo',3),('Lau',2)],
 'chen':[('Chen',3),('Chan',2)], 'yang':[('Young',3),('Yang',2)],
 'huang':[('Wong',2),('Hwang',1)], 'zhao':[('Jow',2),('Chao',2)],
 'zhou':[('Chou',3),('Joo',2)], 'wu':[('Woo',3)], 'xu':[('Shee',2),('Hsu',2)],
 'sun':[('Sun',3)], 'ma':[('Mar',2),('Ma',2)], 'zhu':[('Joo',3),('Jew',1)],
 'hu':[('Hoo',3)], 'guo':[('Gwo',2),('Kwok',2)], 'he':[('Huh',2),('Ho',2)],
 'gao':[('Gow',3),('Kao',2)], 'lin':[('Lin',3),('Lynn',2)],
 'luo':[('Lo',3),('Law',2)], 'zheng':[('Jeng',3),('Cheng',1)],
 'liang':[('Lyang',2),('Leung',2)], 'xie':[('Shyeh',2),('Seah',1)],
 'song':[('Song',3)], 'han':[('Han',3)], 'deng':[('Duhng',2),('Teng',1)],
 'feng':[('Fung',3),('Feng',1)], 'cao':[('Tsow',2),('Chow',2)],
 'peng':[('Pang',2),('Perng',1)], 'tian':[('Tyen',2),('Tien',2)],
 'dong':[('Doong',2),('Tung',2)], 'pan':[('Pan',3)],
 'jiang':[('Jyahng',2),('Chiang',2)], 'cai':[('Tsye',2),('Tsai',2)],
 'yu':[('Yu',3),('Yee',2)], 'du':[('Doo',3)], 'ye':[('Yeh',3),('Yip',2)],
 'cheng':[('Chruhng',2)], 'su':[('Soo',3)], 'wei':[('Way',3)],
 'lv':[('Lyu',3),('Lui',2)], 'ding':[('Deeng',2)], 'ren':[('Ruhn',2)],
 'shen':[('Shruhn',1)], 'yao':[('Yow',3)], 'lu':[('Loo',3)],
 'cui':[('Tsway',2)], 'zhong':[('Jrong',2)], 'tan':[('Tahn',3),('Tan',2)],
 'lu4':[('Loo',3)], 'wang4':[('Wahng',2)], 'fan':[('Fahn',2)],
 'jin':[('Jeen',2)], 'shi':[('Shrih',2),('Shih',2)], 'liao':[('Lyow',2)],
 'jia':[('Jyah',2)], 'xia':[('Shyah',2)], 'fu':[('Foo',3)],
 'fang':[('Fahng',2)], 'bai':[('Bye',2),('Bay',3)], 'zou':[('Dzoh',2)],
 'meng':[('Muhng',2)], 'xiong':[('Shyong',1)], 'qin':[('Cheen',2)],
 'qiu':[('Chyoh',2)], 'jiang2':[('Jyahng',2)], 'yin':[('Een',2)],
 'xue':[('Shyweh',1),('Hsu',1)], 'duan':[('Dwahn',2)], 'lei':[('Lay',3)],
 'hou':[('Hoh',2)], 'long':[('Long',3)], 'tao':[('Tow',2)],
 'li2':[('Lee',3)], 'he4':[('Huh',2)], 'gu':[('Goo',2)],
 'mao':[('Mow',2)], 'hao':[('How',2)], 'gong':[('Gong',3)],
 'shao':[('Shrow',2)], 'wan':[('Wahn',1)], 'qian':[('Chyen',2)],
 'yan':[('Yen',3)], 'wu4':[('Woo',3)], 'dai':[('Dye',2)],
 'mo':[('Mo',2)], 'kong':[('Kong',3)], 'xiang':[('Shyahng',2)],
 'tang':[('Tahng',3),('Tang',2)], 'che':[('Che',3),('Chea',1)],
}

# ---- 名池：英文名 -> 构件拆分 ----
GIVEN_M = [
 ('David','da|vid'),('Jason','jay|son'),('Tom','tom'),
 ('Tommy','tom|my'),('Daniel','dan|yel'),('Mike','mike'),('Michael','my|kel'),
 ('Jack','jack'),('Jackson','jack|son'),('Peter','pee|ter'),('Mark','mark'),
 ('Kevin','kev|in'),('Brian','bry|an'),('Ryan','ry|an'),('Eric','er|ik'),
 ('Adam','a|dam'),('Alan','a|lan'),('Andrew','an|drew'),('Brandon','bran|don'),
 ('Charles','charls'),('Chris','chris'),('Dennis','den|nis'),('Derek','de|rek'),
 ('Donald','don|ald'),('Douglas','dug|las'),('Dylan','dy|lan'),('Edward','ed|ward'),
 ('Edwin','ed|win'),('Ethan','e|than'),('Evan','ev|an'),('Frank','frank'),
 ('George','jorj'),('Gordon','gor|don'),('Harold','ha|rold'),('Henry','hen|ry'),
 ('Howard','how|ard'),('Ian','ee|an'),('James','jayms'),('Jeff','jeff'),
 ('Jerry','jer|ry'),('John','jon'),('Jordan','jor|dan'),('Joseph','jo|sef'),
 ('Justin','jus|tin'),('Ken','ken'),('Leo','lee|o'),('Leon','lee|on'),
 ('Martin','mar|tin'),('Max','max'),('Nathan','na|than'),('Neil','neel'),
 ('Nicholas','ni|cho|las'),('Norman','nor|man'),('Oliver','o|li|ver'),
 ('Owen','o|wen'),('Patrick','pat|rick'),('Philip','phil|ip'),('Ray','ray'),
 ('Raymond','ray|mond'),('Richard','rich|ard'),('Robert','ro|bert'),
 ('Roger','ro|ger'),('Roshan','ro|shan'),('Ronald','ron|ald'),('Sam','sam'),('Scott','scott'),
 ('Sean','shawn'),('Simon','sy|mon'),('Stanley','stan|ley'),('Stephen','stee|ven'),
 ('Ted','ted'),('Thomas','tho|mas'),('Tim','tim'),('Tony','to|ny'),
 ('Victor','vic|tor'),('Vincent','vin|cent'),('Walter','wal|ter'),
 ('Wayne','wayn'),('William','wil|liam'),('Young','young'),('Bo','bo'),
 ('Tao','to'),('Jay','jay'),('Dean','dee|an'),('Roy','roy'),
 ('Nick','nick'),('Paul','pawl'),('Dave','da|v'),('Steve','stee|v'),('Ben','ben'),
 ('Dan','dan'),('Bob','bob'),('Jim','jeem'),('Wes','wes'),('Cole','kole'),
 ('Finn','fin'),('Ivan','e|van'),('Milo','my|lo'),('Nico','nee|ko'), ('Otto','o|to'),
 ('Kai','kai'),('Waylon','way|lon'),('Kairo','kai|ro'),('Ronan','ron|an'),
 ('Kayson','kay|son'),('Wade','wa|de'),('Bowen','bo|wen'),('Rowen','ro|wen'),
 ('Kaison','kai|son'),('Shawn','shawn'),('Jayson','jay|son'),('Rayan','ray|an'),
 ('Lian','li|an'),('Lee','lee'),('Ronnie','ron|nie'),('Bode','bo|de'),
 ('Darian','da|ri|an'),('Rian','ri|an'),('Mayson','may|son'),('Anson','an|son'),
 ('Jenson','jen|son'),('Roan','ro|an'),('Deshawn','de|shawn'),('Jaylon','jay|lon'),
 ('Lyndon','lyn|don'),('Lonnie','lon|nie'),('Don','don'),('Myron','my|ron'),
 ('Donnie','don|nie'),('Jaydon','jay|don'),('Luan','lu|an'),('Dashawn','da|shawn'),
 ('Kaito','kai|to'),('Lyan','ly|an'),('Raylon','ray|lon'),('Jin','jin'),
 ('Suede','sue|de'),('Kayde','kay|de'),('Nakai','na|kai'),('Jun','jun'),
 ('Wali','wa|li'),('Yulian','yu|li|an'),('Rayshawn','ray|shawn'),('Waylyn','way|lyn'),
 ('Derian','de|ri|an'),('Kaydon','kay|don'),('Wayde','way|de'),('Ron','ron'),
 ('Waylin','way|lin'),('Daron','da|ron'),('Kaysin','kay|sin'),('Kaylon','kay|lon'),
 ('Jayshawn','jay|shawn'),('Torian','to|ri|an'),('Vivan','viv|an'),('Dashel','da|shel'),
 ('Rishan','ri|shan'),('Davidson','da|vid|son'),('Deron','de|ron'),('Dakai','da|kai'),
]
GIVEN_F = [
 ('Anna','an|na'),('Amy','ay|mee'),('Alice','a|lice'),('Amanda','a|man|da'),
 ('Angela','an|ge|la'),('Betty','bet|ty'),('Carol','ca|rol'),
 ('Catherine','ca|ther|ine'),('Christina','chris|tee|na'),('Cindy','cin|dy'),
 ('Claire','claire'),('Daisy','day|see'),('Diana','dy|a|na'),('Elena','e|le|na'),
 ('Elizabeth','e|li|za|beth'),('Emily','em|i|ly'),('Emma','em|ma'),('Eva','e|va'),
 ('Evelyn','e|ve|lyn'),('Fiona','fee|o|na'),('Grace','grayce'),('Hannah','han|nah'),
 ('Helen','he|len'),('Jane','jayn'),('Janet','ja|net'),('Jennifer','jen|ni|fer'),
 ('Jenny','jen|ny'),('Jessica','jes|si|ca'),('Julia','ju|lia'),('Karen','ka|ren'),
 ('Kate','kayt'),('Kelly','kel|ly'),('Laura','lau|ra'),('Lily','li|ly'),
 ('Linda','lin|da'),('Lisa','lee|sa'),('Lucy','lu|cy'),('Lynn','lyn'),
 ('Maria','ma|ri|a'),('Mary','mary'),('Maya','may|a'),('Michelle','mi|chelle'),
 ('Nancy','nan|cy'),('Nina','nee|na'),('Olivia','o|li|via'),('Rachel','ra|chel'),
 ('Rebecca','re|bec|ca'),('Rose','rose'),('Ruby','ru|by'),('Sandra','san|dra'),
 ('Sarah','sa|rah'),('Sharon','sha|ron'),('Sue','soo'),('Susan','soo|san'),
 ('Tina','tee|na'),('Victoria','vic|to|ri|a'), ('Wendy','wen|dy'),('Winnie','win|nie'),('Lina','lee|na'),('Fawn','fawn'),('Shirley','shir|ley'),('Shelly','shel|ly'),('Vivian','viv|i|an'),('May','may'),('Kay','kay'),('Fay','fay'),
 ('Ada','a|da'),('Ida','ee|da'),('Iris','eye|ris'),('Jean','jeen'),('Joan','jo|an'),
 ('Clara','cla|ra'),('Nora','no|ra'),('Cora','ko|ra'),('Vera','ve|ra'), ('Zuri','zu|ri'),
 ('Luna','lu|na'),('Riley','ri|ley'),('Kaylee','kay|lee'),('Annie','an|nie'),
 ('London','lon|don'),('Lilian','li|li|an'),('Jenna','jen|na'),('Rayna','ray|na'),
 ('Jaylin','jay|lin'),('Jayda','jay|da'),('Kairi','kai|ri'),('Lyanna','ly|an|na'),
 ('Dana','da|na'),('Kailey','kai|ley'),('Tori','to|ri'),('Jaylee','jay|lee'),
 ('Maylee','may|lee'),('Yuri','yu|ri'),('Layan','lay|an'),('Ann','ann'),
 ('Leena','lee|na'),('Raylee','ray|lee'),('Jayde','jay|de'),('Yuna','yu|na'),
 ('Annalee','an|na|lee'),('Lianna','li|an|na'),('Kaylin','kay|lin'),('Romy','ro|my'),
 ('Kailyn','kai|lyn'),('Rori','ro|ri'),('Tinley','tin|ley'),('Kailee','kai|lee'),
 ('Maylin','may|lin'),('Laynie','lay|nie'),('Denali','de|na|li'),('Lynlee','lyn|lee'),
 ('Donna','don|na'),('Mylee','my|lee'),('Layna','lay|na'),('Deanna','de|an|na'),
 ('Lilyann','li|ly|ann'),('Jaylyn','jay|lyn'),('Raylin','ray|lin'),('Kaylyn','kay|lyn'),
 ('Jennie','jen|nie'),('Linley','lin|ley'),('Rilee','ri|lee'),('Rina','ri|na'),
 ('Kayley','kay|ley'),('Kayan','kay|an'),('Minnie','min|nie'),('Lili','li|li'),
 ('Lulu','lu|lu'),('Kayli','kay|li'),('Jayna','jay|na'),
 ('Leyna','ley|na'),('Rilyn','ri|lyn'),('Lilyan','li|ly|an'),('Kaily','kai|ly'),
 ('Raylyn','ray|lyn'),('Annalyn','an|na|lyn'),('Mayan','may|an'),('Mayli','may|li'),
 ('Leeann','lee|ann'),('Delina','de|li|na'),('Chi','chi'),('Kaida','kai|da'),
 ('Nari','na|ri'),('Layanna','lay|an|na'),('Nana','na|na'),('Jayanna','jay|an|na'),
 ('Sonnie','son|nie'),('Nada','na|da'),('Kaili','kai|li'),('Leeanna','lee|an|na'),
 ('Dena','de|na'),('Rayanna','ray|an|na'),('Minna','min|na'),('Lynley','lyn|ley'),
 ('Luanna','lu|an|na'),('Dari','da|ri'),('Laylin','lay|lin'),('Rianna','ri|an|na'),
 ('Rida','ri|da'),('Kailin','kai|lin'),('Lynda','lyn|da'),('Kayanna','kay|an|na'),
 ('Kayda','kay|da'),('Annali','an|na|li'),
]

FEMALE_CHAR = set('薇娜丽芳婷静雪梅琳玲霞燕娟敏颖瑶琪倩媛洁慧秀萍丹蓉菲妍女妮莉蕾珊怡欣')

def gender_of_char(ch):
    return 'f' if ch in FEMALE_CHAR else 'm'

def build_pool():
    pool = {}
    for g, lst in (('m', GIVEN_M), ('f', GIVEN_F)):
        for n, fr in lst:
            key = fr.replace('|', '').lower()
            pool.setdefault(key, []).append((g, n, fr.split('|')))
    return pool

POOL = build_pool()

def esc(w):
    # 名分度：池内名字按长度粗分（短名更常见）
    return 3 if len(w) <= 6 else 2

def candidates(sylls, topn=6):
    opts = []
    for s in sylls:
        if s not in FRAG: return []
        opts.append(FRAG[s])
    rows = []
    for combo in itertools.product(*opts):
        frs = [c[0] for c in combo]
        if any(f == '' for f in frs[:-1]):   # 吞音只能在末尾
            continue
        key = ''.join(frs).lower()
        if key not in POOL: continue
        for gender, name, frags in POOL[key]:
            strength = sum(c[1] for c in combo) / (3.0 * len(combo))
            score = 100 * (0.55 * strength + 0.25 * (esc(name) / 3.0)) - max(0, len(name) - 7) * 3
            rows.append((name, gender, round(score, 1), '|'.join(f if f else '·' for f in frs)))
    seen = {}
    for r in rows:
        if r[0] not in seen or r[2] > seen[r[0]][2]: seen[r[0]] = r
    return sorted(seen.values(), key=lambda x: -x[2])[:topn]

def tail_candidates(syl, topn=4):
    """单字名：找以该构件结尾的常见名（C 类构件靠音）"""
    if syl not in FRAG: return []
    out = []
    for frag, strength in FRAG[syl]:
        if not frag: continue
        for key, lst in POOL.items():
            for gender, name, parts in lst:
                if len(parts) > 1 and parts[-1] == frag:
                    out.append((name, gender, strength, '-'.join(parts[:-1]) + '-' + frag))
    seen = {}
    for r in out:
        if r[0] not in seen or r[2] > seen[r[0]][2]: seen[r[0]] = r
    return sorted(seen.values(), key=lambda x: (-x[2], len(x[0])))[:topn]

def surname(s):
    if s in SURN:
        return [x[0] for x in sorted(SURN[s], key=lambda y: -y[1])]
    return []

def solve(ming):
    """返回 (整名候选, 尾接候选, 逐字片段)"""
    cs = candidates(ming)
    tc = tail_candidates(ming[0]) if (not cs and len(ming) == 1) else []
    fr = [(x, FRAG.get(x, [])) for x in ming] if not cs and not tc else []
    return cs, tc, fr

def block(tag, ming, xing=None, show_all=True):
    cs, tc, fr = solve(ming)
    if not cs and not tc and not fr: return False
    print(tag)
    if cs:
        for name, g, sc, f in cs[:4]:
            print(f'  {name:9s} {g}  {sc:5.1f}   [{f}]')
    elif tc:
        print('  单字名 · 构件尾接（C 类）：')
        for name, g, st, f in tc:
            print(f'  {name:9s} {g}  {st}      [{f}]')
    else:
        print('  逐字构件（凑不成整名）：')
        for x, f in fr:
            print('    ' + x + ': ' + (', '.join((n if n else '吞音') + f'({w})' for n, w in f) if f else '未收录'))
    if xing:
        sn = surname(xing)
        print('  姓：' + (', '.join(sn) if sn else '未收录'))
        if sn:
            if cs: print(f'   → {cs[0][0]} {sn[0]}')
            elif tc: print(f'   → {tc[0][0]} {sn[0]}')
    print()
    return True

def run(raw, sylls, xing=None):
    print('=' * 46)
    print('输入：' + raw + '   （' + ' '.join(sylls) + '）')
    print('=' * 46)
    if xing:
        block('[主解] 姓 %s + 名 %s' % (xing, ''.join(sylls)), sylls, xing)
        return
    if len(sylls) >= 3:
        if not block('[主解] 姓 %s + 名 %s' % (sylls[0], ''.join(sylls[1:])), sylls[1:], sylls[0]):
            block('[备解] 整名 %s' % ''.join(sylls), sylls)
        return
    if len(sylls) == 2:
        # 先看整名，再看姓+名
        cs_all = candidates(sylls)
        has_surn = sylls[0] in SURN
        if cs_all and has_surn:
            block('[主解] 整名 %s' % ''.join(sylls), sylls)
            block('[备解] 姓 %s + 名 %s' % (sylls[0], sylls[1]), sylls[1:], sylls[0])
        elif has_surn and (candidates(sylls[1:]) or tail_candidates(sylls[1])):
            block('[主解] 姓 %s + 名 %s' % (sylls[0], sylls[1]), sylls[1:], sylls[0])
        else:
            block('[主解] 整名 %s' % ''.join(sylls), sylls)
        return
    block('[主解] 整名 %s' % ''.join(sylls), sylls)

if __name__ == '__main__':
    xing = None
    if '-x' in sys.argv:
        xing = sys.argv[sys.argv.index('-x') + 1]
    raw = [a for a in sys.argv[1:] if not a.startswith('-') and a != xing][0]
    try:
        from pypinyin import lazy_pinyin
    except ImportError:
        print('缺少依赖 pypinyin：pip install pypinyin 后再运行（无拼音转换会把整名当一个音节，输出全是“未收录”）。', file=sys.stderr)
        sys.exit(2)
    sylls = [x.replace('ü', 'v') for x in lazy_pinyin(raw)]
    if xing: xing = xing.replace('ü', 'v')
    run(raw, sylls, xing)
