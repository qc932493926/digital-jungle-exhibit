#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《数字丛林｜30秒故事分镜时间轴表》xlsx
Formula-first: 时间码/出点/时长校验/约束覆盖数全部为活公式。
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = "/workspace/output/数字丛林_30秒故事分镜时间轴表_V1.0.xlsx"

# ---------- 样式 ----------
BODY = "Calibri"
F_TITLE = Font(name=BODY, size=14, bold=True, color="1F3864")
F_HDR = Font(name=BODY, size=10, bold=True, color="FFFFFF")
F_IN = Font(name=BODY, size=10, color="0000FF")          # 蓝 = 硬编码输入
F_FX = Font(name=BODY, size=10, color="000000")          # 黑 = 公式
F_LINK = Font(name=BODY, size=10, color="008000")        # 绿 = 跨表引用
F_BOLD = Font(name=BODY, size=10, bold=True, color="000000")
F_NOTE = Font(name=BODY, size=9, color="595959")

FILL_HDR = PatternFill("solid", fgColor="2E7D32")
FILL_SUB = PatternFill("solid", fgColor="E8F5E9")
FILL_WARN = PatternFill("solid", fgColor="FFF9C4")
FILL_CHK = PatternFill("solid", fgColor="C8E6C9")
FILL_BAND = PatternFill("solid", fgColor="F5FBF6")

THIN = Side(style="thin", color="B7D7C0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
WRAP_C = Alignment(wrap_text=True, vertical="center", horizontal="center")

# ---------- 五株分镜数据 ----------
# 每条: (段号, 时长s, 画面内容, 运镜/转场, 旁白/台词, 字幕, 音效, 约束编号, 素材需求)
PLANTS = [
    {
        "name": "苹婆",
        "title": "《七姐诞的供桌上，为什么有它？》",
        "subtitle": "一颗凤眼果的岭南节日记忆",
        "beats": ["00 开场", "01 反常识发现", "02 自然答案", "03 走进生活", "04 意外知识"],
        "shots": [
            ("00", 4, "岭南七姐诞供桌夜景。红烛、灯笼、供果盘，镜头从供桌全景缓推至其中一盘红色果荚。", "缓推 dolly in",
             "旁白：七姐诞的供桌上，为什么会出现这种红色果实？", "七姐诞的供桌上，\n为什么有它？",
             "环境夜虫 + 远处锣鼓 + 烛火噼啪", "G-01,G-03,G-05,A-05", "供桌全景 / 供品静物 / 苹婆果荚特写"),
            ("01", 4, "红色果荚特写，果实缓缓沿腹缝线裂开，露出 3 粒黑亮种子，形态如凤眼。", "固定 + 果实形变动画",
             "旁白：它就是苹婆，也叫凤眼果。", "苹婆 · 又名凤眼果",
             "果壳开裂的清脆声（真实质感）", "A-01,A-02,A-03", "苹婆果荚剖面序列帧（开裂 12 帧）"),
            ("01", 3, "果荚未熟转熟的色彩变化：青绿 → 鲜红朱红，饱满挂于枝头。", "时间流逝叠化 dissolve",
             "旁白：它的果实通常在夏末秋初成熟。", "夏末秋初 · 果期与七夕前后相近",
             "轻快弦乐渐入 + 蝉鸣", "A-02,A-08,G-05", "果荚成熟度序列帧 / 枝叶环境"),
            ("02", 4, "枝头果荚开裂微距，黑亮种子在红皮映衬下呈凤眼状。", "微距推进 + 浅景深",
             "旁白：果皮鲜红至朱红，厚革质；种子黑褐色至黑色，有光泽。", "红皮黑籽 · 形似凤眼",
             "细微木质摩擦 + 弦乐持续", "A-02,A-03", "果皮/种子分离微距图层（4层）"),
            ("03", 3, "姑娘们围坐案前：穿针乞巧、剪纸、织绣，手工艺品陈列。灯火暖黄，绘本化场景。", "横移 pan",
             "旁白：在广东一些地方，人们会将苹婆果作为七姐诞的供品，向七姐乞巧。", "岭南乞巧 · 向七姐乞巧",
             "穿针声 + 织机声 + 女孩轻笑", "A-05,A-06", "乞巧场景（手部/器物/人物）"),
            ("03", 3, "供品特写：苹婆果实与粽子、糖果、纸花并列摆盘，突出它只是供品中的一项。", "固定 + 轻微横移",
             "旁白：祈求心灵手巧、生活美满。", "祈求心灵手巧 · 生活美满",
             "弦乐柔化 + 灯火环境音", "A-05,A-07", "供品全景（苹婆在其中一项，不独占）"),
            ("03", 3, "传统手工艺品展示：巧果、纸扎、绣品，暖色灯火。", "缓拉 dolly out",
             "旁白：随着这一习俗流传，苹婆也有了一个特别的名字——七姐果。", "七姐果",
             "弦乐推进", "A-05,A-06", "工艺品静物组"),
            ("04", 3, "供品不足的果农与空置果盘，引入「另一株相似植物」的悬念。", "固定 + 光影收暗",
             "旁白：但苹婆本身结实率不高，供品不够时……", "供品不够时，谁来当替身？",
             "弦乐转沉 + 环境留白", "A-03,A-07", "果农 / 空供盘 / 悬念氛围"),
            ("04", 3, "假苹婆与苹婆并列出现：叶片形态、果实大小、种子特征三点差异逐一点亮标注。", "左右分屏对比 + 标注引线",
             "旁白：长得相似的近亲植物假苹婆，也会被请来替代。", "假苹婆：另一种植物，并非苹婆的变态",
             "对比音效（左右声道）+ 弦乐收", "A-04,A-07,G-04", "苹婆 vs 假苹婆对照图（左苹婆右假苹婆）/ 三点差异标注层"),
        ],
    },
    {
        "name": "猪笼草",
        "title": "《捕虫笼里的意外住客》",
        "subtitle": "一只敞开的陷阱，如何成为微型生态空间？",
        "beats": ["00 开场", "01 反常识发现", "02 结构答案", "03 研究发现", "04 反转"],
        "shots": [
            ("00", 4, "热带丛林夜色，一只猪笼草捕虫笼悬于叶末，笼盖完全敞开，灯下泛着蜜液光泽。", "缓推 + 微距",
             "旁白：一只奇特的小瓶子悬挂在叶片末端。它的笼盖始终敞开，却能捕获前来觅食的昆虫。", "捕虫笼里的意外住客",
             "夜间虫鸣 + 水滴 + 低频氛围", "B-01,G-03", "捕虫笼整体 / 夜色丛林环境"),
            ("01", 4, "笼盖敞开特写：镜头绕行半圈，始终强调盖子不关闭。", "环绕 orbit",
             "旁白：笼盖一直敞开，为什么还能抓住昆虫？", "笼盖一直敞开，为什么还能抓住昆虫？",
             "持续虫鸣 + 疑问音", "B-02,B-03", "捕虫笼多角度环绕序列"),
            ("02", 3, "科学可视化：捕虫笼剖面展开为特化叶片结构，笼盖、唇部、笼身、卷须逐一标注。", "剖面展开动画",
             "旁白：原来，这个小瓶子并不是花或果实，而是猪笼草由叶片特化形成的捕虫笼。", "不是花，不是果实 —— 是特化的叶子",
             "科普式结构音 + 弦乐", "B-02,B-07", "捕虫笼结构剖面图（4 部位标注）"),
            ("02", 3, "笼口蜜液渗出微距，鲜艳笼缘吸引一只昆虫靠近。", "微距跟焦",
             "旁白：笼口分泌的蜜液和鲜明的颜色吸引昆虫。", "蜜液与鲜明的颜色",
             "液滴黏稠音 + 虫翅振动", "B-01,B-02", "笼口蜜液微距 / 昆虫接近"),
            ("02", 4, "昆虫滑落：踩上湿滑笼缘失足，顺笼壁跌入笼中。全程笼盖静止敞开。", "跟随下摇 tilt down",
             "旁白：湿润的笼缘让昆虫失去抓附能力，最终跌入笼中。", "重力与湿滑表面",
             "滑落摩擦音 + 落入水声", "B-03,G-05", "昆虫滑落序列帧 / 湿滑笼缘材质"),
            ("03", 3, "笼液中分解过程，以科学动画表现（半透明示意），非恐怖。", "微距 + 示意叠加",
             "旁白：笼液帮助分解猎物，猪笼草从中补充生长所需的矿质营养。", "分解 · 补给矿质营养",
             "低频溶解音（克制）", "B-04", "分解科学动画（禁止黏液怪物造型）"),
            ("03", 3, "珠海实验室场景：研究者俯身观察笼中，手电光、记录板。", "过肩 + 手电光扫",
             "旁白：但研究者在广东珠海发现了更有趣的现象。", "广东珠海 · 研究者的意外发现",
             "实验室环境音 + 笔尖沙沙", "B-08", "实验室场景 / 研究者形象 / 观察道具"),
            ("03", 3, "笼液中蚊幼虫真实形态与活动状态特写（分节体节、摆动）。", "微距",
             "旁白：随着捕虫笼逐渐老化，笼液中竟然还能有蚊子孵化。", "笼液中的蚊子孵化",
             "细微水声", "B-05", "蚊幼虫真实形态动画（不可画成普通水中小虫）"),
            ("04", 3, "镜头从老化的笼缓缓拉开，显现整株猪笼草与热带丛林自然环境。", "缓拉 dolly out + 环境全貌",
             "旁白：对猪笼草来说，这里是一处捕虫陷阱；对另一种生命来说，却可能是一处成长的水域。", "一处捕虫陷阱 · 一处成长的水域",
             "弦乐收束 + 环境虫鸣回归", "B-06,G-04", "老化捕虫笼 + 完整自然环境全景（不可只留局部）"),
        ],
    },
    {
        "name": "贝叶棕",
        "title": "《一片叶子，怎么变成一本书？》",
        "subtitle": "贝叶棕与傣族贝叶经",
        "beats": ["00 开场", "01 反常识发现", "02 材料与工艺", "03 一叶中的文明", "04 生命秘密"],
        "shots": [
            ("00", 4, "西双版纳佛寺檐下，一位老人手捧一叠竹青色书页，翻开。", "固定 + 微光",
             "旁白：古代傣族人使用的书页，竟然不是纸，而是一片片树叶！", "一片叶子，怎么变成一本书？",
             "寺院风铃 + 远处诵经（环境）", "G-03,C-04", "佛寺场景 / 老人形象 / 贝叶写本"),
            ("01", 3, "巨大的掌状扇形叶片从中心向外放射分裂，遮天蔽日。", "上摇 tilt up + 广角",
             "旁白：这就是贝叶棕，一种高大的棕榈树。", "贝叶棕 · 巨大的掌状扇形叶",
             "叶片沙沙风声 + 低频", "C-01,C-05", "贝叶棕全株（掌状扇形叶，非椰子/鱼尾葵）"),
            ("02", 3, "选叶：老农在林间挑选合适叶片，刀割取下、压平、裁整成细长书页。", "手部特写组接",
             "旁白：人们挑选合适的叶片，经过加工、压平和裁整。", "挑选 · 加工 · 压平 · 裁整",
             "刀割声 + 压平闷响 + 剪刀咔嚓", "C-02,G-05", "叶片加工全流程工序镜头组"),
            ("02", 3, "铁笔刻写：金属笔尖在叶面刻出细密刻痕，未上色时文字为浅凹痕。", "极微距 + 侧光",
             "旁白：人们用铁笔在叶片上刻下文字。", "铁笔刻写",
             "金属刻划沙沙声（清晰）", "C-02,C-03", "铁笔刻写微距（严禁毛笔/钢笔造型）"),
            ("02", 3, "显色工序：刻痕经处理后字迹清晰显现，深色字迹浮现在叶面。", "叠化 + 字迹渐显",
             "旁白：再经过显色处理，让字迹清晰地留在叶面。", "显色 · 字迹留存",
             "液滴轻响 + 弦乐微扬", "C-03", "显色前后对比层 / 叶面文字特写"),
            ("03", 4, "成册的贝叶经摊开，旁边是傣族生活器物：经桌、纸伞、织物。", "俯拍滑移",
             "旁白：贝叶经不仅记录佛教经典，还保存着历法、医药、历史、文学和傣族人的生活知识。", "历法 · 医药 · 历史 · 生活",
             "翻页声 + 弦乐铺底", "C-04,C-09", "成册贝叶经 / 傣族生活器物组（内容不可全为经文）"),
            ("03", 3, "文字特写：叶面上呈现不同内容的刻写行（医方、历法、日常记述）。", "横移扫过叶面",
             "旁白：一片片叶子，就这样成为知识传承的载体。", "一片叶子 · 一个载体",
             "弦乐柔化", "C-04,C-09", "多内容叶面纹理（佛教+历法+医药+生活）"),
            ("04", 3, "巨树全貌仰拍：巨大、密集的分枝花序从树冠顶端抽出。", "仰拍上摇 + 长焦",
             "旁白：贝叶棕需要生长数十年，才迎来一生唯一一次开花。", "生长数十年 · 一生只开一次花序",
             "低频轰鸣渐起 + 弦乐高点", "C-05,C-06,C-08", "树冠顶部花序全景 + 仰拍（不可画成每年开花）"),
            ("04", 2, "果实出现、花序结果，母株缓慢衰败——生命终点。", "固定延时",
             "旁白：结出果实后，母株便会死亡。", "结果之后 · 母株走向生命终点",
             "弦乐转沉 + 风声", "C-06", "开花→结果→母株衰败延时（不可开花后立即枯萎）"),
            ("04", 2, "暮色中完整的贝叶棕：高大树干、巨大扇形叶冠、顶部花序，全然自然景观。", "缓拉 dolly out + 定格",
             "旁白：原来，一片普通的树叶，也能成为传承文明的书页。", "一片叶子 · 一段文明",
             "弦乐收束 + 暮色环境音", "C-07,G-04", "完整生长环境全景（不可停在花/叶特写）"),
        ],
    },
    {
        "name": "可可",
        "title": "《巧克力，真的长在树上吗？》",
        "subtitle": "从可可果到巧克力的奇妙变化",
        "beats": ["00 开场", "01 反常识发现", "02 果实里的秘密", "03 风味变化", "04 最终答案"],
        "shots": [
            ("00", 4, "雨林树干特写：树皮上直接开出一簇簇微小白花，无枝无叶关联。", "固定 + 微推",
             "旁白：在热带雨林里，可可树不像许多果树那样把果实挂在细枝末端。", "巧克力，真的长在树上吗？",
             "雨林环境音（滴水/鸟鸣）+ 弦乐", "D-02,G-03", "可可树干 + 老茎生花特写（果实不可直接从树皮冒出）"),
            ("01", 3, "花授粉后子房膨大，幼果从花基部发育长大。", "延时生长",
             "旁白：而是在老树干和粗枝上开花结果。", "老茎生花结果",
             "生长氛围音 + 弦乐", "D-02", "花→幼果发育延时序列（不可直接长出成熟果）"),
            ("01", 3, "成熟可可果特写：长椭圆形，明显纵向棱沟，较厚果皮。果色为橙黄带红褐斑。", "环绕微距",
             "旁白：那些像小橄榄球一样的大果子，就是巧克力原料的来源。", "像小橄榄球一样的大果子",
             "果皮摩擦 + 弦乐", "D-03,G-05", "可可果多角度环绕（果色不可统一鲜黄）"),
            ("02", 4, "果实剖开：厚厚果壳内，白色果肉包裹多粒种子，清晰分明。", "剖面展开动画",
             "旁白：厚厚的可可果壳里面，排列着一粒粒被白色果肉包裹的种子。", "白果肉包裹的可可豆",
             "剖壳声 + 湿润质感音", "D-04", "可可果剖面（严禁棕色可可豆/巧克力块）"),
            ("02", 3, "取出的新鲜可可豆浅灰白色，毫无巧克力色泽与香气（角色闻了闻摇头）。", "固定特写",
             "旁白：这些种子就是可可豆。而新鲜可可豆并没有我们熟悉的浓郁巧克力香气。", "新鲜可可豆，没有巧克力香气",
             "轻微嗅闻声 + 弦乐留白", "D-04,D-08", "新鲜可可豆特写（未烘焙）"),
            ("03", 4, "发酵工序：可可豆堆置发酵槽，微生物活动的科学可视化叠加（半透明微观示意）。", "俯拍 + 微观叠加",
             "旁白：可可豆经过发酵，在微生物和种子内部生化反应的共同作用下。", "发酵 · 微生物与生化变化",
             "低沉发酵气泡音 + 科普音", "D-05", "发酵工序 + 微生物科学动画（严禁泡水表现）"),
            ("03", 3, "干燥：竹席上摊晒可可豆，日光下颜色渐深；随后烘焙设备低温烘焙。", "日景延时 + 设备特写",
             "旁白：随后经过干燥和烘焙，熟悉的可可香气才进一步发展出来。", "干燥 → 烘焙",
             "干燥沙沙 + 烘焙低频", "D-06", "干燥晒场 + 烘焙工序（顺序不可颠倒）"),
            ("03", 3, "去壳：脱去种皮，褐色可可仁滚出；研磨成可可液块。", "机械特写 + 微距",
             "旁白：再经过去壳、研磨和调配。", "去壳 → 研磨",
             "机械运转 + 研磨声", "D-06", "去壳/研磨工序（工艺设备形态需真实）"),
            ("04", 3, "调配后的巧克力成品，但镜头随即拉开回到可可树——不是广告结尾。", "成品特写 + 快速拉远",
             "旁白：人们将这些原本藏在果实里的种子，变成了香气浓郁的巧克力。", "植物、微生物与人类技艺，共同创造",
             "弦乐高潮 + 环境回归", "D-01,D-07,G-04", "巧克力成品 + 拉回可可树的连续镜头"),
        ],
    },
    {
        "name": "荔枝",
        "title": "《果子还没熟，买卖已经谈好了》",
        "subtitle": "蔡襄《荔枝谱》里的果园交易与保鲜智慧",
        "beats": ["00 开场", "01 反常识发现", "02 生长与经营", "03 保鲜智慧", "04 意外反转"],
        "shots": [
            ("00", 4, "北宋福州荔枝园，春季，细小白色花序初开；布衣商人提契书缓步入园。", "跟拍 + 缓推",
             "旁白：北宋福州的荔枝园里，春天刚刚到来。荔枝树开出了细小的花，果实还没有长成。", "果子还没熟，买卖已经谈好了",
             "弦乐古意 + 农具/脚步 + 鸟鸣", "E-01,E-02,E-04,G-03", "宋代荔枝园 / 布衣商人 / 契书"),
            ("01", 3, "商人沿花期估算整片果林收成，与果农席地订立买卖契约，双方按手。", "过肩 + 契约特写",
             "旁白：他们估算整片果林的收成，提前与种植者订立契约。", "花期订林 · 果实未熟已立约",
             "纸张展开 + 画押声 + 弦乐", "E-02,E-10", "立契场景（宋代器物与服饰）"),
            ("02", 3, "生长蒙太奇：羽状复叶展开、细小分枝花序、幼果膨大、成熟果垂串。", "延时 + 匹配剪辑",
             "旁白：经过生长发育，逐渐形成一串串果实。对果农和商人来说，荔枝是一项需要提前安排的生产与经营活动。", "羽状复叶 · 细小花序 · 成串果实",
             "自然声 + 弦乐渐进", "E-03,E-04", "荔枝生长序列（不可从树干直接长出/不可葡萄结构）"),
            ("02", 3, "成熟果垂于枝头特写：近球形或卵圆形，红色果皮密布鳞斑状细小突起。", "微距横移",
             "旁白：蔡襄在《荔枝谱》中，留下了北宋福建荔枝花期订林的真实记录。", "据《荔枝谱》记载",
             "枝叶轻响 + 弦乐", "E-03,E-06,G-05", "荔枝果鳞斑果皮微距（禁止光滑圆球/尖刺）"),
            ("03", 4, "红盐法第一步：盐梅卤浸泡佛桑花，滤出红色浸液，置于陶瓮。", "工序特写组接",
             "旁白：人们用盐梅卤浸泡佛桑花，调制出红色浸液。", "盐梅卤浸佛桑花 → 制成红色浸液",
             "液体浸泡声 + 陶瓮声", "E-05", "盐梅卤/佛桑花/红色浸液工序（严禁普通盐水）"),
            ("03", 3, "红盐法第二步：荔枝浸入红液，再捞出晾晒于竹架，色泽转为深红。", "工序特写 + 晾晒全景",
             "旁白：再将荔枝浸入其中，经过晾晒制成红盐荔枝。", "浸泡 → 晾晒",
             "浸泡 + 竹架轻响 + 弦乐", "E-05", "浸泡/晾晒工序（严禁现代食品加工设备）"),
            ("03", 3, "画面叠加文字「据《荔枝谱》记载：三四年不生虫」，随后呈现蔡襄原话「然绝无正味」。", "固定 + 文字叠加",
             "旁白：蔡襄记载，这种方法可以让荔枝三四年不生虫。但他紧接着又说：然绝无正味。", "据《荔枝谱》记载：三四年不生虫\n然绝无正味",
             "弦乐转折 + 环境留白", "E-06,E-07", "文字叠加版式 / 蔡襄语录（须标原典出处）"),
            ("04", 3, "水浮陆转：古代货船装载红盐荔枝水路转运，岸上陆路商队接续。", "平移 + 蒙太奇",
             "旁白：经过加工的荔枝，再通过水路与陆路运往京师及更远的地方。", "水浮陆转",
             "水声 + 脚步 + 弦乐推进", "E-08", "古代船只/货物装载/陆路商队（不可增加时间、路线、数量）"),
            ("04", 4, "从装船待运的红盐荔枝缓缓转回自然环境中的荔枝树，果实鲜活、羽状复叶清晰。", "叠化转场 + 缓拉",
             "旁白：一颗果实，就这样连接起果园、商人和远方的市场。", "从果园到远方，再回到植物本身",
             "弦乐收束 + 蝉鸣回归", "E-09,G-04", "加工荔枝→鲜荔枝树转场（末镜必须回到植物本体）"),
        ],
    },
]

# ---------- 约束引用表（编号, 摘要, 级别, 适用范围, 所属株） ----------
CONSTS = [
    ("G-01", "画面比例 1920×1080 横版", "硬", "文件级", "全部"),
    ("G-03", "避免大量文字覆盖画面", "硬", "全片", "全部"),
    ("G-04", "末镜回到完整自然环境", "硬", "全片", "全部"),
    ("G-05", "色彩自然不过度发黄发白", "软", "全片", "全部"),
    ("A-01", "蓇葖果沿腹缝线开裂", "硬", "单株", "苹婆"),
    ("A-02", "果皮鲜红至朱红厚革质/种子黑褐有光泽", "硬", "单株", "苹婆"),
    ("A-03", "每荚 1—4 粒种子", "硬", "单株", "苹婆"),
    ("A-04", "假苹婆是另一种植物，需区分", "硬", "单株", "苹婆"),
    ("A-05", "岭南七夕乞巧习俗：供果/灯火/穿针/工艺品", "硬", "单株", "苹婆"),
    ("A-06", "可绘本化但不虚构人物朝代仪式", "硬", "单株", "苹婆"),
    ("A-07", "苹婆仅为供品之一，不夸大", "硬", "单株", "苹婆"),
    ("A-08", "果期夏末秋初与七夕相近", "软", "单株", "苹婆"),
    ("B-01", "自然真实纪录片质感，避免过度奇幻", "硬", "单株", "猪笼草"),
    ("B-02", "捕虫笼形态真实（盖/唇/身/卷须）", "硬", "单株", "猪笼草"),
    ("B-03", "昆虫靠重力滑落，笼盖绝不关闭", "硬", "单株", "猪笼草"),
    ("B-04", "笼液分解用科学动画，不恐怖", "硬", "单株", "猪笼草"),
    ("B-05", "蚊幼虫形态真实", "硬", "单株", "猪笼草"),
    ("B-06", "末镜保留自然环境", "硬", "单株", "猪笼草"),
    ("B-07", "捕虫笼是特化叶片非花非果", "软", "单株", "猪笼草"),
    ("B-08", "珠海研究呈现为研究者发现", "软", "单株", "猪笼草"),
    ("C-01", "掌状扇形叶，不得画成椰子/鱼尾葵", "硬", "单株", "贝叶棕"),
    ("C-02", "加工后成细长贝叶书页", "硬", "单株", "贝叶棕"),
    ("C-03", "铁笔刻写+显色，非毛笔/钢笔", "硬", "单株", "贝叶棕"),
    ("C-04", "傣族传统写本形态，非普通纸质经书", "硬", "单株", "贝叶棕"),
    ("C-05", "花序自树冠顶端抽出", "硬", "单株", "贝叶棕"),
    ("C-06", "一次性开花，结果后母株死亡", "硬", "单株", "贝叶棕"),
    ("C-07", "回到完整生长环境", "硬", "单株", "贝叶棕"),
    ("C-08", "数十年生长，一生一次花序", "软", "单株", "贝叶棕"),
    ("C-09", "内容含历法医药历史生活", "软", "单株", "贝叶棕"),
    ("D-01", "纪录片质感，非食品广告/教程", "硬", "单株", "可可"),
    ("D-02", "老茎生花结果，不可直接冒出", "硬", "单株", "可可"),
    ("D-03", "长椭球+纵棱+厚果皮，果色不统一鲜黄", "硬", "单株", "可可"),
    ("D-04", "白果肉包裹多粒种子，非棕色豆/巧克力块", "硬", "单株", "可可"),
    ("D-05", "发酵=微生物+生化变化，非泡水", "硬", "单株", "可可"),
    ("D-06", "发酵→干燥→烘焙→去壳→研磨→调配", "硬", "单株", "可可"),
    ("D-07", "甜味来自配方添加的糖", "硬", "单株", "可可"),
    ("D-08", "新鲜可可豆无浓郁香气", "软", "单株", "可可"),
    ("E-01", "植物纪录片+宋代历史人文结合，非美食广告", "硬", "单株", "荔枝"),
    ("E-02", "北宋福州，无唐代/杨贵妃/贡荔枝路线", "硬", "单株", "荔枝"),
    ("E-03", "羽状复叶+鳞斑状果皮", "硬", "单株", "荔枝"),
    ("E-04", "表现开花结果过程，非直接长出", "硬", "单株", "荔枝"),
    ("E-05", "红盐法顺序正确，非普通盐水/现代设备", "硬", "单株", "荔枝"),
    ("E-06", "「三四年不生虫」须标注据《荔枝谱》记载", "硬", "单株", "荔枝"),
    ("E-07", "表现「然绝无正味」的取舍", "硬", "单株", "荔枝"),
    ("E-08", "水浮陆转，不增加时间/路线/数量", "硬", "单株", "荔枝"),
    ("E-09", "末镜转回荔枝树本体", "硬", "单株", "荔枝"),
    ("E-10", "花期订林记录", "软", "单株", "荔枝"),
    ("U-01", "登场白逐字一致", "硬", "交互", "交互"),
    ("U-02", "「去找它」邀请语逐字一致", "硬", "交互", "交互"),
    ("U-03", "不承诺现场一定有成熟果实", "硬", "交互", "交互"),
    ("U-04", "地图指向真实植株", "硬", "交互", "交互"),
    ("U-05", "角色性格设定一致", "硬", "交互", "交互"),
    ("U-06", "画中画：角色位于右下角", "硬", "交互", "交互"),
]

BEATS_HDR = ["段号", "叙事段落", "时长(秒)", "入点(秒)", "出点(秒)",
             "画面内容", "运镜/转场", "旁白/台词", "屏幕字幕", "音效/配乐",
             "生成批次", "准确性约束", "素材需求", "备注"]


def style_header(ws, row=1, ncols=None, fill=FILL_HDR):
    ncols = ncols or ws.max_column
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = F_HDR
        cell.fill = fill
        cell.alignment = WRAP_C
        cell.border = BORDER


SUMMARY_ROWS = {}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb = Workbook()

    # ============ Sheet 1: 使用说明 ============
    ws = wb.active
    ws.title = "使用说明"
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 100
    ws["A1"] = "《数字丛林》30秒故事分镜时间轴表 V1.0"
    ws["A1"].font = F_TITLE
    ws.merge_cells("A1:B1")

    notes = [
        ("编制依据", "《任务一 互动内容策划与平面视觉成果制作》文档中 5 株已完成的「30秒故事视频脚本 V1.0」，逐段拆解为可拍摄镜头。未新增文档之外的科学结论。"),
        ("交付定位", "本表为「研究中心」交付物之一，属内容/分镜规格；专业动画、视频成片、UI专业设计与软件程序由外协完成。"),
        ("时长约束", "每条视频 30 秒，由本表「时长(秒)」列求和校验，超出即不合格。"),
        ("AI生成批次", "「生成批次」列按 15 秒自动分段：A = 0~15s，B = 15~30s。H3 单次生成上限 15 秒，故 30 秒成片需 2 段并用首尾帧衔接（见备注）。"),
        ("颜色约定", "蓝色字体 = 硬编码输入（可直接改）；黑色字体 = 公式（自动计算，勿改）；绿色字体 = 跨表引用。"),
        ("约束列", "「准确性约束」列引用《科学准确性约束清单_验收表.md》的编号。外协每条镜头须逐条自检，我方按该清单验收。"),
        ("如何使用", "1) 外协按「素材需求」列备齐资产；2) 按「画面内容/运镜」制作；3) 按「旁白/字幕/音效」配音与上字幕；4) 回填「备注」列说明偏离项；5) 交付前确认「时长校验」为通过。"),
        ("待甲方确认", "文档中 7 处笔误与「6 株还是 5 株」的口径问题，见《科学准确性约束清单_验收表.md》第 7 节，本表暂按 5 株制作。"),
    ]
    r = 3
    for k, v in notes:
        ws.cell(row=r, column=1, value=k).font = F_BOLD
        c = ws.cell(row=r, column=2, value=v)
        c.font = F_NOTE
        c.alignment = WRAP
        ws.row_dimensions[r].height = 34
        r += 1

    r += 1
    ws.cell(row=r, column=1, value="图例").font = F_BOLD
    r += 1
    ws.cell(row=r, column=1, value="输入格").font = F_IN
    ws.cell(row=r, column=2, value="蓝色：硬编码，可修改").font = F_NOTE
    r += 1
    ws.cell(row=r, column=1, value="公式格").font = F_FX
    ws.cell(row=r, column=2, value="黑色：自动计算，请勿覆盖").font = F_NOTE
    r += 1
    ws.cell(row=r, column=1, value="跨表引用").font = F_LINK
    ws.cell(row=r, column=2, value="绿色：引用其他工作表的计算结果").font = F_NOTE

    # ============ Sheet 2: 总览（先占位，植物表建好后回填公式） ============
    ov = wb.create_sheet("总览")
    ov["A1"] = "总览 · 五株植物"
    ov["A1"].font = F_TITLE
    ov.merge_cells("A1:H1")
    hdr = ["植物", "故事标题", "镜头数", "时长合计(秒)", "时长校验", "已覆盖约束数", "未覆盖硬约束", "状态"]
    for i, h in enumerate(hdr, start=1):
        ov.cell(row=3, column=i, value=h)
    style_header(ov, 3, len(hdr))

    for i, p in enumerate(PLANTS):
        row = 4 + i
        sh = p["name"]
        ov.cell(row=row, column=1, value=sh).font = F_IN
        ov.cell(row=row, column=2, value=p["title"]).font = F_IN
        ov.cell(row=row, column=3, value=f"=COUNTA('{sh}'!$A$4:$A$40)").font = F_LINK
        ov.cell(row=row, column=4, value="=0").font = F_LINK   # 回填
        ov.cell(row=row, column=5, value=f'=IF(D{row}=30,"✓ 通过","✗ 不符")').font = F_FX
        ov.cell(row=row, column=6, value="=0").font = F_LINK   # 回填
        ov.cell(row=row, column=7, value="=0").font = F_LINK   # 回填
        ov.cell(row=row, column=8, value=f'=IF(AND(E{row}="✓ 通过",G{row}=0),"可交制作","待补")').font = F_FX
        for c in range(1, 9):
            ov.cell(row=row, column=c).border = BORDER
            ov.cell(row=row, column=c).alignment = WRAP
        ov.cell(row=row, column=5).fill = FILL_CHK
        ov.cell(row=row, column=8).fill = FILL_CHK
    last = 3 + len(PLANTS)
    tot = last + 1
    ov.cell(row=tot, column=1, value="合计").font = F_BOLD
    ov.cell(row=tot, column=3, value=f"=SUM(C4:C{last})").font = F_BOLD
    ov.cell(row=tot, column=4, value=f"=SUM(D4:D{last})").font = F_BOLD
    ov.cell(row=tot, column=5, value=f'=IF(D{tot}=30*COUNTA(A4:A{last}),"✓ 全部 30 秒","✗ 有偏差")').font = F_BOLD
    for c in range(1, 9):
        ov.cell(row=tot, column=c).border = BORDER
        ov.cell(row=tot, column=c).fill = FILL_SUB
    ov.cell(row=tot, column=8, value=f'=IF(COUNTIF(H4:H{last},"可交制作")=COUNTA(A4:A{last}),"✓ 全部就绪","部分待补")').font = F_BOLD
    ov.cell(row=tot, column=8).fill = FILL_CHK

    for col, w in zip("ABCDEFGH", [12, 34, 10, 14, 12, 14, 16, 14]):
        ov.column_dimensions[col].width = w
    ov.freeze_panes = "A4"

    # ============ Sheets 3-7: 分镜表 ============
    stat_start = 4
    stat_end = 2 + len(CONSTS)
    plant_names = [p["name"] for p in PLANTS]
    for p in PLANTS:
        sh_name = p["name"]
        s = wb.create_sheet(sh_name)

        s["A1"] = f'{sh_name}｜{p["title"]}'
        s["A1"].font = F_TITLE
        s.merge_cells("A1:N1")
        s["A2"] = f'副标题：{p["subtitle"]}　|　总时长须为 30 秒　|　[硬]=不可违反　[软]=倾向性要求'
        s["A2"].font = F_NOTE
        s.merge_cells("A2:N2")

        for i, h in enumerate(BEATS_HDR, start=1):
            s.cell(row=3 - 1, column=i)  # placeholder to keep index
        # 表头放在第 2 行? 统一：第3行表头，第4行起数据
        for i, h in enumerate(BEATS_HDR, start=1):
            s.cell(row=3, column=i, value=h)
        style_header(s, 3, len(BEATS_HDR))

        start = 4
        for j, (beat, dur, pic, move, line, sub, sfx, cons, assets) in enumerate(p["shots"]):
            row = start + j
            beat_label = p["beats"][int(beat)] if beat.isdigit() and int(beat) < len(p["beats"]) else beat
            s.cell(row=row, column=1, value=f"S{j+1:02d}").font = F_IN
            s.cell(row=row, column=2, value=beat_label).font = F_IN
            s.cell(row=row, column=3, value=dur).font = F_IN
            # 入点公式
            if j == 0:
                s.cell(row=row, column=4, value=0).font = F_FX
            else:
                s.cell(row=row, column=4, value=f"=E{row-1}").font = F_FX
            s.cell(row=row, column=5, value=f"=D{row}+C{row}").font = F_FX
            s.cell(row=row, column=6, value=pic).font = F_IN
            s.cell(row=row, column=7, value=move).font = F_IN
            s.cell(row=row, column=8, value=line).font = F_IN
            s.cell(row=row, column=9, value=sub).font = F_IN
            s.cell(row=row, column=10, value=sfx).font = F_IN
            # 生成批次：按入点自动判定 A(0-15) / B(15-30)
            s.cell(row=row, column=11, value=f'=IF(D{row}<15,"A","B")').font = F_FX
            s.cell(row=row, column=12, value=cons).font = F_IN
            s.cell(row=row, column=13, value=assets).font = F_IN
            s.cell(row=row, column=14, value="").font = F_IN
            for c in range(1, 15):
                s.cell(row=row, column=c).border = BORDER
                s.cell(row=row, column=c).alignment = WRAP
            if j % 2 == 1:
                for c in range(1, 15):
                    if s.cell(row=row, column=c).fill.fgColor.rgb in (None, "00000000"):
                        s.cell(row=row, column=c).fill = FILL_BAND
            s.row_dimensions[row].height = 76

        lastrow = start + len(p["shots"]) - 1
        # 小计与校验
        sr = lastrow + 2
        SUMMARY_ROWS[sh_name] = {"total": sr, "covered": sr + 1, "uncovered": sr + 2}
        s.cell(row=sr, column=2, value="时长合计（秒）").font = F_BOLD
        s.cell(row=sr, column=3, value=f"=SUM(C{start}:C{lastrow})").font = F_BOLD
        s.cell(row=sr, column=4, value=f'=IF(C{sr}=30,"✓ 通过","✗ 不符：当前 "&C{sr}&" 秒")').font = F_BOLD
        for c in range(2, 5):
            s.cell(row=sr, column=c).fill = FILL_CHK
            s.cell(row=sr, column=c).border = BORDER

        cr = sr + 1
        pcol = get_column_letter(6 + plant_names.index(sh_name))
        s.cell(row=cr, column=2, value="已覆盖约束数（本株镜头引用）").font = F_BOLD
        s.cell(row=cr, column=4,
               value=f'=SUMPRODUCT(((约束引用!$D${stat_start}:$D${stat_end}="全片")+(约束引用!$D${stat_start}:$D${stat_end}="单株")*(约束引用!$E${stat_start}:$E${stat_end}="{sh_name}"))*(约束引用!{pcol}${stat_start}:{pcol}${stat_end}>0))'
               ).font = F_FX
        s.cell(row=cr, column=4).fill = FILL_CHK
        s.cell(row=cr, column=4).border = BORDER

        cr2 = cr + 1
        s.cell(row=cr2, column=2, value="未覆盖硬约束数").font = F_BOLD
        s.cell(row=cr2, column=4,
               value=f'=SUMPRODUCT(((约束引用!$D${stat_start}:$D${stat_end}="全片")+(约束引用!$D${stat_start}:$D${stat_end}="单株")*(约束引用!$E${stat_start}:$E${stat_end}="{sh_name}"))*(约束引用!$C${stat_start}:$C${stat_end}="硬")*(约束引用!{pcol}${stat_start}:{pcol}${stat_end}=0))'
               ).font = F_FX
        s.cell(row=cr2, column=4).fill = FILL_CHK
        s.cell(row=cr2, column=4).border = BORDER

        for col, w in zip(["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N"],
                          [7, 12, 9, 10, 10, 46, 18, 40, 26, 26, 10, 20, 34, 16]):
            s.column_dimensions[col].width = w
        s.freeze_panes = "C4"

    # ============ 约束引用表 ============
    cs = wb.create_sheet("约束引用")
    cs["A1"] = "约束引用与覆盖统计"
    cs["A1"].font = F_TITLE
    cs.merge_cells("A1:J1")
    cs["A2"] = "「已覆盖」= 该约束编号是否出现在对应分镜表的「准确性约束」列中（自动统计）。适用范围：通用/视频 = 分镜表内解决；交互 = 交互环节解决。"
    cs["A2"].font = F_NOTE
    cs.merge_cells("A2:J2")
    chdr = ["编号", "约束摘要", "级别", "适用范围", "所属植物",
            "苹婆", "猪笼草", "贝叶棕", "可可", "荔枝"]
    for i, h in enumerate(chdr, start=1):
        cs.cell(row=3, column=i, value=h)
    style_header(cs, 3, len(chdr))

    for i, (code, txt, lvl, scope, owner) in enumerate(CONSTS):
        row = 3 + 1 + i
        cs.cell(row=row, column=1, value=code).font = F_IN
        cs.cell(row=row, column=2, value=txt).font = F_IN
        cs.cell(row=row, column=3, value=lvl).font = F_IN
        cs.cell(row=row, column=4, value=scope).font = F_IN
        cs.cell(row=row, column=5, value=owner).font = F_IN
        for k, pn in enumerate(plant_names):
            col = 6 + k
            if scope == "交互":
                cs.cell(row=row, column=col, value=0).font = F_NOTE
            else:
                # 覆盖次数：M 列为逗号分隔的编号串，用 SUMPRODUCT+ISNUMBER+SEARCH 精确匹配
                cs.cell(row=row, column=col,
                        value=f"=SUMPRODUCT(--ISNUMBER(SEARCH($A{row},'{pn}'!$L$4:$L$40)))").font = F_FX
        for c in range(1, 11):
            cs.cell(row=row, column=c).border = BORDER
            cs.cell(row=row, column=c).alignment = WRAP
    lastc = 2 + len(CONSTS)
    sr = lastc + 2
    cs.cell(row=sr, column=1, value="合计").font = F_BOLD
    cs.cell(row=sr, column=2, value="已覆盖约束数 / 未覆盖硬约束数").font = F_BOLD
    for k, pn in enumerate(plant_names):
        col = 6 + k
        cl = get_column_letter(col)
        # 已覆盖：适用范围属于该株（单株且属于本株，或全片）
        # 未覆盖硬约束：硬约束 且 属于本株 且 覆盖次数为0
        cs.cell(row=sr, column=col,
                value=f'=SUMPRODUCT((($D$3:$D${lastc}="全片")+($D$3:$D${lastc}="单株")*($E$3:$E${lastc}="{pn}"))*({cl}$3:{cl}${lastc}>0))&" / "&'
                      f'SUMPRODUCT((($D$3:$D${lastc}="全片")+($D$3:$D${lastc}="单株")*($E$3:$E${lastc}="{pn}"))*($C$3:$C${lastc}="硬")*({cl}$3:{cl}${lastc}=0))'
                ).font = F_BOLD
        cs.cell(row=sr, column=col).fill = FILL_CHK
        cs.cell(row=sr, column=col).border = BORDER
        cs.cell(row=sr, column=col).alignment = WRAP_C
    for c in range(1, 11):
        cs.cell(row=sr, column=c).border = BORDER
    for col, w in zip("ABCDEFGHIJ", [10, 42, 8, 12, 12, 11, 11, 11, 11, 11]):
        cs.column_dimensions[col].width = w
    cs.freeze_panes = "A4"

    # ---- 回填总览的动态引用 ----
    for i, p in enumerate(PLANTS):
        row = 4 + i
        sh = p["name"]
        sr = SUMMARY_ROWS[sh]
        ov.cell(row=row, column=4, value=f"='{sh}'!$C${sr['total']}").font = F_LINK
        ov.cell(row=row, column=6, value=f"='{sh}'!$D${sr['covered']}").font = F_LINK
        ov.cell(row=row, column=7, value=f"='{sh}'!$D${sr['uncovered']}").font = F_LINK

    # ---- 打印设置：横向 + 缩放到一页宽 + 标题行重复 ----
    for wsx in wb.worksheets:
        wsx.page_setup.orientation = "landscape"
        wsx.page_setup.paperSize = wsx.PAPERSIZE_A3
        wsx.page_setup.fitToWidth = 1
        wsx.page_setup.fitToHeight = 0
        wsx.sheet_properties.pageSetUpPr.fitToPage = True
        wsx.print_options.horizontalCentered = True
        wsx.page_margins.left = wsx.page_margins.right = 0.25
        wsx.page_margins.top = wsx.page_margins.bottom = 0.35
        wsx.oddFooter.right.text = "&P / &N"
        wsx.oddFooter.left.text = "数字丛林 · 30秒故事分镜时间轴表 V1.0"
        if wsx.title in ("总览", "约束引用"):
            wsx.print_title_rows = "3:3"
        elif wsx.title not in ("使用说明",):
            wsx.print_title_rows = "3:3"

    wb.save(OUT)
    print("saved:", OUT)
    print("sheets:", wb.sheetnames)


if __name__ == "__main__":
    main()
