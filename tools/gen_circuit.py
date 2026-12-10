#!/usr/bin/env python3
"""生成「电路与实例」6 篇：每篇含真实电路原理图与数值例子。"""
import pathlib
from circuit import Schem

# 页内第二张图：手写 SVG（Schem 只画原理图，这些是波形 / 频段 / 对照图）。
# 规范见 WRITING_GUIDE.md：figure 内不能有空行，svg 不写 width/height，颜色只用 class。
FIG_RC_DEBOUNCE = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：RC 加施密特把抖动的按键沿整形成一次干净跳变">
<text class="th" x="380" y="30" text-anchor="middle">RC 把抖动抹平，施密特把沿整干净</text>
<text class="ts" x="40" y="76" dominant-baseline="middle">原始</text>
<line class="l" x1="140" y1="56" x2="220" y2="56"/>
<line class="l" x1="220" y1="56" x2="220" y2="96"/>
<line class="l" x1="220" y1="96" x2="236" y2="96"/>
<line class="l" x1="236" y1="96" x2="236" y2="56"/>
<line class="l" x1="236" y1="56" x2="248" y2="56"/>
<line class="l" x1="248" y1="56" x2="248" y2="96"/>
<line class="l" x1="248" y1="96" x2="262" y2="96"/>
<line class="l" x1="262" y1="96" x2="262" y2="56"/>
<line class="l" x1="262" y1="56" x2="272" y2="56"/>
<line class="l" x1="272" y1="56" x2="272" y2="96"/>
<line class="l" x1="272" y1="96" x2="660" y2="96"/>
<text class="ts" x="246" y="44" text-anchor="middle">抖动 5~20 ms</text>
<text class="ts" x="40" y="156" dominant-baseline="middle">RC 后</text>
<line class="ld" x1="140" y1="148" x2="650" y2="148"/>
<text class="ts" x="658" y="148" dominant-baseline="middle">VIH</text>
<line class="ld" x1="140" y1="164" x2="650" y2="164"/>
<text class="ts" x="658" y="164" dominant-baseline="middle">VIL</text>
<line class="l" x1="140" y1="136" x2="220" y2="136"/>
<line class="l" x1="220" y1="136" x2="300" y2="168"/>
<line class="l" x1="300" y1="168" x2="400" y2="176"/>
<line class="l" x1="400" y1="176" x2="660" y2="176"/>
<text class="ts" x="40" y="236" dominant-baseline="middle">整形后</text>
<line class="l" x1="140" y1="216" x2="330" y2="216"/>
<line class="l" x1="330" y1="216" x2="330" y2="256"/>
<line class="l" x1="330" y1="256" x2="660" y2="256"/>
<text class="ta" x="420" y="238" dominant-baseline="middle">只翻一次</text>
<line class="ld" x1="330" y1="128" x2="330" y2="266"/>
<rect class="bg" x="40" y="272" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="290" text-anchor="middle" dominant-baseline="middle">RC 把快速抖动平均掉，施密特的回差保证输出只翻一次</text>
<text class="ts" x="380" y="308" text-anchor="middle" dominant-baseline="middle">τ 要盖住抖动时长，但别大到让按键摸起来迟钝——1~10 ms 是常用区间</text>
</svg>
<figcaption>图 2：同一次按键的三个阶段。RC 负责把毛刺压下去，回差负责让沿只翻一次</figcaption>
</figure>'''

FIG_FLYBACK = '''<figure class="fig">
<svg viewBox="0 0 760 340" class="dg" role="img" aria-label="图 2：有无续流二极管时 MOS 漏极电压的差别">
<text class="th" x="380" y="30" text-anchor="middle">断电瞬间，漏极电压去了哪里</text>
<line class="ld" x1="300" y1="52" x2="300" y2="272"/>
<text class="ts" x="300" y="46" text-anchor="middle">关断瞬间</text>
<text class="ts" x="40" y="110" dominant-baseline="middle">无续流二极管</text>
<line class="ld" x1="150" y1="110" x2="650" y2="110"/>
<text class="ts" x="658" y="110" dominant-baseline="middle">VCC</text>
<line class="l" x1="150" y1="150" x2="300" y2="150"/>
<line class="l" x1="300" y1="150" x2="300" y2="56"/>
<line class="l" x1="300" y1="56" x2="318" y2="92"/>
<line class="l" x1="318" y1="92" x2="336" y2="106"/>
<line class="l" x1="336" y1="106" x2="370" y2="110"/>
<line class="l" x1="370" y1="110" x2="650" y2="110"/>
<text class="ta" x="400" y="62" dominant-baseline="middle">尖峰可达上百伏</text>
<text class="ts" x="40" y="250" dominant-baseline="middle">有续流二极管</text>
<line class="ld" x1="150" y1="210" x2="650" y2="210"/>
<text class="ts" x="658" y="210" dominant-baseline="middle">VCC</text>
<line class="l" x1="150" y1="250" x2="300" y2="250"/>
<line class="l" x1="300" y1="250" x2="300" y2="204"/>
<line class="l" x1="300" y1="204" x2="650" y2="210"/>
<text class="ta" x="330" y="196" dominant-baseline="middle">钳在 VCC + 0.7 V</text>
<rect class="bg" x="40" y="280" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="298" text-anchor="middle" dominant-baseline="middle">电感电流不能突变，断电瞬间 L·di/dt 把漏极顶到远超 MOS 耐压的电压</text>
<text class="ts" x="380" y="316" text-anchor="middle" dominant-baseline="middle">续流二极管给这股电流一条回路——它不是可选项，是 MOS 的保命件</text>
</svg>
<figcaption>图 2：两条波形的差别就是一只二极管。上面那根尖峰是击穿 MOS 的真凶</figcaption>
</figure>'''

FIG_DECOUP_BANDS = '''<figure class="fig">
<svg viewBox="0 0 760 310" class="dg" role="img" aria-label="图 2：不同容值的去耦电容各自覆盖的频段">
<text class="th" x="380" y="30" text-anchor="middle">去耦不是一个电容的事，是一组电容分工</text>
<text class="ts" x="230" y="62" text-anchor="middle">10 µF 电解 / 钽</text>
<rect class="b1" x="140" y="70" width="180" height="28" rx="7"/>
<text class="ts" x="230" y="84" text-anchor="middle" dominant-baseline="middle">低频纹波、负载突变</text>
<text class="ts" x="385" y="106" text-anchor="middle">0.1 µF 陶瓷</text>
<rect class="b2" x="270" y="114" width="230" height="28" rx="7"/>
<text class="ts" x="385" y="128" text-anchor="middle" dominant-baseline="middle">中频开关噪声（最关键）</text>
<text class="ts" x="535" y="150" text-anchor="middle">1 nF 小封装</text>
<rect class="b3" x="450" y="158" width="170" height="28" rx="7"/>
<text class="ts" x="535" y="172" text-anchor="middle" dominant-baseline="middle">高频边沿</text>
<line class="l" x1="120" y1="220" x2="660" y2="220" marker-end="url(#arr)"/>
<text class="ts" x="668" y="220" dominant-baseline="middle">f</text>
<line class="l" x1="140" y1="216" x2="140" y2="224"/>
<text class="ts" x="140" y="240" text-anchor="middle">1k</text>
<line class="l" x1="230" y1="216" x2="230" y2="224"/>
<text class="ts" x="230" y="240" text-anchor="middle">10k</text>
<line class="l" x1="320" y1="216" x2="320" y2="224"/>
<text class="ts" x="320" y="240" text-anchor="middle">100k</text>
<line class="l" x1="410" y1="216" x2="410" y2="224"/>
<text class="ts" x="410" y="240" text-anchor="middle">1M</text>
<line class="l" x1="500" y1="216" x2="500" y2="224"/>
<text class="ts" x="500" y="240" text-anchor="middle">10M</text>
<line class="l" x1="590" y1="216" x2="590" y2="224"/>
<text class="ts" x="590" y="240" text-anchor="middle">100M</text>
<rect class="bg" x="40" y="256" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="274" text-anchor="middle" dominant-baseline="middle">电容有寄生电感，超过自谐振频率后反而变成电感——所以要大小搭配</text>
<text class="ts" x="380" y="292" text-anchor="middle" dominant-baseline="middle">小电容管高频，但只有贴近引脚才有效：回路面积一大，它就提前失效</text>
</svg>
<figcaption>图 2：三档容值覆盖三个频段。只放一个 10 µF，高频那一段等于没去耦</figcaption>
</figure>'''

FIG_LEVEL_SHIFT = '''<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：三种电平转换方案的适用范围对比">
<text class="th" x="380" y="30" text-anchor="middle">三种电平转换，先问方向和速度</text>
<rect class="b1" x="36" y="56" width="224" height="170" rx="9"/>
<text class="tb" x="148" y="82" text-anchor="middle" dominant-baseline="middle">电阻分压</text>
<text class="ts" x="148" y="114" text-anchor="middle" dominant-baseline="middle">两个电阻分压</text>
<text class="ts" x="148" y="142" text-anchor="middle" dominant-baseline="middle">方向：单向 5V→3.3V</text>
<text class="ts" x="148" y="170" text-anchor="middle" dominant-baseline="middle">速度：受 RC 限制，慢</text>
<text class="ts" x="148" y="198" text-anchor="middle" dominant-baseline="middle">场合：模拟量、低速</text>
<rect class="b2" x="282" y="56" width="224" height="170" rx="9"/>
<text class="tb" x="394" y="82" text-anchor="middle" dominant-baseline="middle">MOS 双向</text>
<text class="ts" x="394" y="114" text-anchor="middle" dominant-baseline="middle">一只 NMOS + 两端上拉</text>
<text class="ts" x="394" y="142" text-anchor="middle" dominant-baseline="middle">方向：双向自动</text>
<text class="ts" x="394" y="170" text-anchor="middle" dominant-baseline="middle">速度：几百 kHz</text>
<text class="ts" x="394" y="198" text-anchor="middle" dominant-baseline="middle">场合：I2C 这类开漏总线</text>
<rect class="b5" x="528" y="56" width="224" height="170" rx="9"/>
<text class="tb" x="640" y="82" text-anchor="middle" dominant-baseline="middle">专用转换芯片</text>
<text class="ts" x="640" y="114" text-anchor="middle" dominant-baseline="middle">电平转换 IC</text>
<text class="ts" x="640" y="142" text-anchor="middle" dominant-baseline="middle">方向：按型号定</text>
<text class="ts" x="640" y="170" text-anchor="middle" dominant-baseline="middle">速度：可到几十 MHz</text>
<text class="ts" x="640" y="198" text-anchor="middle" dominant-baseline="middle">场合：SPI、并行总线</text>
<rect class="bg" x="40" y="240" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">分压只适合模拟量和低速单向信号，用它接 SPI 时钟一定出问题</text>
<text class="ts" x="380" y="276" text-anchor="middle" dominant-baseline="middle">双向总线（I2C）只能用 MOS 方案或专用芯片，分压做不到双向</text>
</svg>
<figcaption>图 2：选哪种只看两件事——信号是单向还是双向，速度有多快</figcaption>
</figure>'''

FIG_BOOT_MODE = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：BOOT 引脚决定的三种启动来源与串口下载流程">
<text class="th" x="380" y="30" text-anchor="middle">BOOT 引脚决定从哪取第一条指令</text>
<text class="ts" x="130" y="62" text-anchor="middle">BOOT0</text>
<text class="ts" x="230" y="62" text-anchor="middle">BOOT1</text>
<text class="ts" x="360" y="62" text-anchor="middle">从哪启动</text>
<rect class="b2" x="100" y="78" width="360" height="30" rx="7"/>
<text class="ts" x="130" y="93" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="230" y="93" text-anchor="middle" dominant-baseline="middle">×</text>
<text class="ts" x="360" y="93" text-anchor="middle" dominant-baseline="middle">主 Flash（正常运行）</text>
<rect class="b3" x="100" y="116" width="360" height="30" rx="7"/>
<text class="ts" x="130" y="131" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="230" y="131" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="360" y="131" text-anchor="middle" dominant-baseline="middle">系统存储器（串口下载）</text>
<rect class="b1" x="100" y="154" width="360" height="30" rx="7"/>
<text class="ts" x="130" y="169" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="230" y="169" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="360" y="169" text-anchor="middle" dominant-baseline="middle">内置 SRAM（调试用）</text>
<rect class="b1" x="500" y="78" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="93" text-anchor="middle" dominant-baseline="middle">① BOOT0 置 1</text>
<line class="la" x1="610" y1="108" x2="610" y2="120" marker-end="url(#arr-a)"/>
<rect class="b1" x="500" y="122" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="137" text-anchor="middle" dominant-baseline="middle">② 复位，进 bootloader</text>
<line class="la" x1="610" y1="152" x2="610" y2="164" marker-end="url(#arr-a)"/>
<rect class="b1" x="500" y="166" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="181" text-anchor="middle" dominant-baseline="middle">③ 串口下载固件</text>
<line class="la" x1="610" y1="196" x2="610" y2="208" marker-end="url(#arr-a)"/>
<rect class="b2" x="500" y="210" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="225" text-anchor="middle" dominant-baseline="middle">④ BOOT0 回 0，再复位</text>
<rect class="bg" x="40" y="254" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">BOOT0 必须下拉到 GND，悬空时它会随机——表现就是「有时上电不启动」</text>
<text class="ts" x="380" y="290" text-anchor="middle" dominant-baseline="middle">开发板常做成跳线或按键；量产板直接下拉，少一个出错的地方</text>
</svg>
<figcaption>图 2：左边是三种启动来源，右边是串口下载的四步。忘了第 ④ 步，下次上电还会进 bootloader</figcaption>
</figure>'''
from pagegen import ROOT


def page(path, level, tags, summary, h1, abstract, sections, deepen, pitfalls, questions):
    parts = ['---', 'level: %s' % level, 'tags: [%s]' % ', '.join(tags),
             'summary: %s' % summary, '---', '', '# ' + h1, '',
             '> [!ABSTRACT] 一句话版本']
    parts += ['> - ' + a for a in abstract]
    for title, body in sections:
        parts += ['', title, '', body.strip()]
    parts += ['', '## 深化：' + deepen[0], '']
    parts += ['- ' + b for b in deepen[1]]
    parts += ['', '> [!TIP] ' + deepen[2][0], '> ' + deepen[2][1]]
    parts += ['', '## 常见坑', '']
    parts += ['%d. %s' % (i, p) for i, p in enumerate(pitfalls, 1)]
    parts += ['', '## 自测题', '']
    for q, a in questions:
        parts += ['', '> [!QUESTION] %s' % q, '> %s' % a]
    p = ROOT / 'docs' / (path + '.md')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('\n'.join(parts).rstrip() + '\n', encoding='utf-8')


# ============ 1. 元件与读图 ============
sym = Schem()
sym.res_h(50, 200, 150, 'R 电阻')
sym.cap_v(300, 120, 180, 'C 电容')
sym.led_v(430, 115, 185, 'LED')
sym.nmos(590, 150, 'Q1')
sym.note(125, 190, '阻值 / 功率')
sym.note(300, 200, '容值 / 耐压')
sym.note(430, 205, '压降 / 电流')
sym.note(590, 205, 'Vgs / 导通电阻')

example = Schem(vb=(0, 0, 760, 210))
example.vcc(300, 34)
example.res_v(300, 34, 92, 'R1 1 kΩ')
example.led_v(300, 92, 152, '红色 LED')
example.gnd(300, 152, '')
example.note(470, 70, 'I = 3 mA', 'c-val')
example.note(470, 100, 'P_R = 9 mW', 'c-val')
example.note(470, 130, '选 1/4 W', 'c-val')

page(
    'circuit/basics', '基础', ['电路', '电阻', '电容', 'LED', '三极管', 'MOS管', '欧姆定律'],
    '从电阻、电容、LED 到三极管与 MOS 的符号和读图方法，配两个可直接照着算的电路例子。',
    '常用元件与电路读图',
    ['读原理图先认符号，再问三件事：电流从哪来、经过什么、回到哪里。',
     '限流电阻按欧姆定律算，功率按 `I²R` 验算；两个都要算，只算一个会烧元件。',
     '电容看容值与耐压，MOS 看 Vgs 与导通电阻，LED 看压降与最大电流。'],
    [
        ('## 一、先看懂四个符号',
         '原理图不是画实物，而是用符号表达连接关系。下面四个符号覆盖了嵌入式里八成的电路：\n\n'
         + sym.render('图 1：电阻、电容、LED 与 NMOS 的常见画法', head='符号长得可以不同，连接关系才是关键')
         + '\n\n- **电阻**：阻碍电流，标阻值与功率；\n'
         '- **电容**：隔直流通交流，标容值与耐压；\n'
         '- **LED**：有方向，阳极接高电位侧，标压降与最大电流；\n'
         '- **NMOS**：栅极电压控制漏源导通，标 Vgs 与 Rds(on)。'),
        ('## 二、读图的三个问题',
         '拿到一张原理图，按这个顺序问：\n\n'
         '1. **电从哪来**：VCC 是 5 V 还是 3.3 V？有没有经过 LDO？\n'
         '2. **经过什么**：电阻限流、电容滤波、二极管防反接、三极管驱动？\n'
         '3. **回到哪里**：GND 是否共地？开关控制的是高边还是低边？\n\n'
         '> [!TIP] 先找 GND 符号\n> 很多初学者看不懂图，是因为没先找到地。找到地之后，电流路径立刻清楚。\n\n'
         '把顺序固定下来，熟练之后几十秒就能把一张图看个大概：\n\n'
         '1. **先找电源和地。** 确认有几路电压（5 V、3.3 V、VDDA），每一路从哪来、经过什么稳压。电源理不清楚，后面都是猜。\n'
         '2. **再看主芯片的三件套。** 晶振、复位、去耦——它们决定芯片能不能跑起来，比业务电路优先。\n'
         '3. **然后顺着信号走一遍。** 从输入（传感器、按键）到处理（MCU）再到输出（LED、驱动、通信），每遇到一个元件就问「它在这儿干什么」。\n'
         '4. **最后看保护件。** 上拉下拉、限流电阻、TVS、续流二极管，平时不起作用，出事时才体现价值。\n\n'
         '> [!TIP] 看不懂的元件先圈起来，别卡住\n'
         '> 一张图里总有几个一时认不出的器件。先标记、继续往下看，整体结构清楚之后再回头查型号——很多时候从它所处的位置就能猜出用途。'),
        ('## 三、例子：算一个 LED 限流电阻',
         '5 V 电源点亮红色 LED（压降约 2 V），期望电流 3 mA：\n\n'
         '```text\nR = (VCC - Vf) / I = (5 - 2) / 0.003 ≈ 1000 Ω\nP = I² × R = 0.003² × 1000 = 0.009 W\n```\n\n'
         + example.render('图 2：5 V 点亮红色 LED 的完整回路', foot='选 1 kΩ / 1/4 W 电阻即可，留一倍余量更稳')
         + '\n\n结论：选 **1 kΩ、1/4 W** 的电阻。若想更亮，把电阻降到 510 Ω，电流约 5.9 mA，仍在常见 LED 的 20 mA 上限内。'),
        ('## 四、单位与标注要看清',
         '| 标注 | 含义 | 常见错误 |\n| --- | --- | --- |\n'
         '| `104` | 10 × 10⁴ pF = 100 nF | 当成 104 μF |\n'
         '| `473` | 47 × 10³ pF = 47 nF | 忽略末位是倍率 |\n'
         '| `1R0` | 1.0 Ω | 读成 10 Ω |\n'
         '| `10V 100u` | 100 μF / 10 V 耐压 | 忽略耐压 |\n\n'
         '三位数码的读法统一是「前两位是有效数字，第三位是 10 的几次方，单位 pF」。记住几个最常见的就够用：\n\n'
         '```text\n'
         '104 → 10 × 10⁴ pF = 100 nF = 0.1 µF   最常见的去耦电容\n'
         '103 → 10 × 10³ pF = 10 nF\n'
         '224 → 22 × 10⁴ pF = 220 nF\n'
         '220 → 22 × 10⁰ pF = 22 pF            晶振负载电容常见值\n'
         '```\n\n'
         '注意最后两行：`224` 和 `220` 只差一个数字，容量却差了一万倍。把晶振的 22 pF 错焊成 220 nF，晶振直接不起振——这是很典型的「照着丝印抓错元件」。\n\n'
         '**耐压同样不能省着选。** 电解电容的耐压要留一倍余量：5 V 电路上用 10 V 耐压的，12 V 电路上用 25 V 的。卡着上限用，纹波尖峰一冲就鼓包，而且是用一段时间之后才坏，调试阶段完全看不出来。\n\n'
         '> [!TIP] 贴片电阻的标注也有两套\n'
         '> 三位数码（`103` = 10 kΩ）和四位数码（`1002` = 10 kΩ）并存，还有 E96 的字母码。拿不准就直接用万用表量——比对着放大镜猜快，也不会把 `1R0` 和 `100` 搞混。'),
    ],
    ('数值要留余量，不要卡上限',
     ['电阻功率算出来 9 mW，就选 1/4 W（250 mW），余量接近 25 倍。',
      '电容耐压要高于实际电压的 1.5～2 倍，尤其是电解电容。',
      'LED 电流按 60%～80% 最大值设计，寿命和一致性都更好。'],
     ('器件参数不是越快越大越好', '限流电阻选小了会过流，电容耐压选低了会击穿，余量是可靠性的一部分。')),
    ['只看阻值不看功率', 'LED 接反仍通电', '电容耐压按 5 V 电路选 6.3 V',
     '把 104 读成 104 μF', 'NMOS 的栅极悬空'],
    [('读原理图时应该先问哪三个问题？',
      '电从哪来（电源电压）、经过什么（限流/滤波/驱动）、回到哪里（是否共地、控制高边还是低边）。'),
     ('5 V 点亮压降 2 V 的红色 LED，期望 3 mA，限流电阻取多少？',
      '约 1 kΩ；功率 I²R = 9 mW，选 1/4 W 电阻有足够余量。'),
     ('电容标注 104 表示多少？',
      '10 × 10⁴ pF = 100 nF；末位是倍率，不是直接读数。'),
     ('NMOS 栅极为什么不能悬空？',
      '悬空时栅极电荷会被噪声影响，管子可能误导通；应加下拉电阻明确关断状态。')],
)

# ============ 2. LED 与按键 ============
ledbtn = Schem(vb=(0, 0, 760, 220))
ledbtn.vcc(120, 48, 'P1.0')
ledbtn.res_v(120, 48, 106, 'R1 330 Ω')
ledbtn.led_v(120, 106, 166, 'LED')
ledbtn.gnd(120, 166, '')
ledbtn.note(240, 72, '低电平点亮', 'c-val')
ledbtn.note(240, 104, 'I ≈ 9 mA', 'c-val')
ledbtn.vcc(520, 48, 'VCC 5V')
ledbtn.res_v(520, 48, 106, 'R2 10 kΩ')
ledbtn.sw_h(430, 610, 128, '')
ledbtn.wire(520, 106, 520, 128)
ledbtn.cap_v(650, 128, 178, 'C1 100 nF')
ledbtn.wire(610, 128, 650, 128)
ledbtn.gnd(650, 178, '')
ledbtn.wire(520, 128, 400, 128)
ledbtn.note(520, 158, 'KEY', 'c-val')
ledbtn.note(520, 205, '未按下为高，按下为低；C1 硬件消抖', 'ts')

page(
    'circuit/led-button', '基础', ['LED', '按键', '上拉电阻', '限流电阻', '消抖'],
    'LED 限流电阻与按键上拉/下拉的完整计算，含低电平驱动、灌电流和 RC 消抖两张实例电路。',
    'LED 与按键：两个最常用电路',
    ['51 的灌电流能力通常强于拉电流，LED 优先接成 IO 低电平点亮。',
     '按键必须有一个明确电平：上拉电阻让未按下为高，按下接地为低。',
     '硬件消抖用 RC，软件消抖用两次确认；两者可以叠加但不要互相依赖。'],
    [
        ('## 一、LED 电路怎么算',
         '51 的 P1 口输出低电平时能灌入电流，所以典型接法是：VCC → 限流电阻 → LED → IO。\n\n'
         '限流电阻公式：`R = (VCC - Vf) / I`。5 V 电源、红色 LED 压降约 2 V，取 8 mA：\n\n'
         '```text\nR = (5 - 2) / 0.008 = 375 Ω  → 取 330 Ω 或 390 Ω\nI = 3 / 330 ≈ 9.1 mA\n```\n\n'
         + ledbtn.render('图 1：左边 LED 低电平点亮，右边按键上拉加 RC 消抖')
         + '\n\n> [!NOTE] 为什么不是 IO 直接驱动\n> IO 输出能力有限，且高电平拉电流通常弱于低电平灌电流。继电器、蜂鸣器一律加驱动管。'),
        ('## 二、按键为什么要上拉',
         '未按下时，如果引脚什么都不接，电平是悬空的，读数随机。上拉 10 kΩ 到 VCC 后：\n\n'
         '- 未按下：引脚被拉到高电平；\n'
         '- 按下：引脚接地，读到低电平；\n'
         '- 电流只有 5 V / 10 kΩ = 0.5 mA，功耗可忽略。\n\n'
         '下拉电阻则相反：未按下为低，按下接 VCC 为高。选哪种取决于你的逻辑习惯。'),
        ('## 三、RC 消抖的时间常数',
         '图 1 中 R2=10 kΩ、C1=100 nF，时间常数 `τ = RC = 1 ms`。按键抖动通常 5～20 ms，所以实际工程中：\n\n'
         '- RC 负责滤掉几毫秒内的毛刺；\n'
         '- 软件再做 10～20 ms 二次确认。\n\n'
         '电容太大按下边沿会变慢，太小滤波效果不足；1～10 ms 是常用区间。\n\n'
         + FIG_RC_DEBOUNCE + '\n\n'
         '看中间那条曲线就明白 RC 在干什么：它把抖动期间的快速跳变**平均**成一条缓慢变化的斜坡。'
         '但斜坡本身带来一个新问题——电压会在逻辑门的阈值附近停留很久，'
         '普通 CMOS 输入在这段时间里会反复翻转，甚至因为两只管子同时导通而发热。\n\n'
         '所以 RC 后面要接**施密特触发器**。它有回差（上升沿按 VIH 判、下降沿按 VIL 判），'
         '电压进入阈值区后不会来回跳，输出只干净地翻一次。51 的普通 IO 不是施密特输入，'
         '所以纯 RC 消抖在 51 上效果有限；STM32 的 GPIO 输入带施密特，情况好得多。\n\n'
         '取值上有个现实的权衡：\n\n'
         '| τ = RC | 滤波效果 | 手感 |\n| --- | --- | --- |\n'
         '| 0.1 ms | 基本没用，抖动照样穿过去 | 跟手 |\n'
         '| 1 ms | 滤掉毛刺，长抖动仍需软件补 | 跟手 |\n'
         '| 10 ms | 大部分抖动被吃掉 | 略有延迟，可接受 |\n'
         '| 100 ms | 彻底干净 | 明显迟钝，像卡了一下 |\n\n'
         '**1~10 ms 配合软件二次确认**是性价比最高的组合：硬件负责把毛刺压到软件采样周期以下，'
         '软件负责最终判定。想只靠硬件做到彻底干净，代价一定是手感变差。'),
        ('## 四、实例：把 LED 换成蜂鸣器',
         '蜂鸣器工作电流常达 20～30 mA，接近或超过 IO 能力。做法是把 LED 换成「电阻 + NPN 三极管」：\n\n'
         'IO → 1 kΩ → 三极管基极；三极管集电极接蜂鸣器负极，蜂鸣器正极接 VCC，发射极接地。\n\n'
         '基极电流约 `(5-0.7)/1k ≈ 4.3 mA`，按 hFE=50 估算可驱动约 200 mA，足够。'),
    ],
    ('灌电流与拉电流不对称',
     ['51 低电平灌电流通常强于高电平拉电流，LED 接低边驱动更稳。',
      ' Ports 在复位瞬间状态不确定，LED 可能短暂闪一下；这不代表程序出错。',
      '按键上拉电阻取 4.7～10 kΩ 都常见；太小浪费电流，太大易受干扰。'],
     ('先量引脚电平再改代码', '按键“有时没反应”时，先用万用表量未按下与按下时的引脚电压。')),
    ['LED 不串限流电阻', '按键输入悬空不加上拉/下拉', '上拉电阻取 100 Ω 造成无谓耗电',
     'RC 消抖电容取得过大导致边沿过缓', '蜂鸣器直接由 IO 驱动'],
    [('5 V 电源、红色 LED 压降 2 V，取 8 mA 时限流电阻约多少？',
      '约 375 Ω，工程上取 330 Ω 或 390 Ω；对应电流约 9 mA 或 7.7 mA。'),
     ('按键为什么必须上拉或下拉？',
      '否则未按下时引脚悬空、读数随机；上拉使未按下为高、按下接地为低。'),
     ('10 kΩ 与 100 nF 的 RC 时间常数是多少？',
      'τ = RC = 1 ms；实际还要配合软件 10～20 ms 二次确认来消抖。'),
     ('为什么蜂鸣器要用三极管驱动？',
      '蜂鸣器电流常达 20～30 mA，超过或接近 IO 能力；用三极管放大电流并隔离 IO。')],
)

# ============ 3. 51 最小系统 ============
m51 = Schem(vb=(0, 0, 760, 260))
m51.ic(300, 60, 160, 140, 'STC89C52',
       [('L', 'XTAL1'), ('L', 'XTAL2'), ('L', 'RST'), ('L', 'EA'), ('R', 'VCC'), ('R', 'GND')])
m51.vcc(560, 104, 'VCC 5V')
m51.wire(540, 104, 560, 104)
m51.gnd(560, 164, '')
m51.wire(540, 164, 560, 164)
m51.cap_v(560, 104, 164, 'C3 100 nF')
m51.crystal(90, 280, 104, 'Y1 11.0592 MHz')
m51.wire(280, 104, 300, 104)
m51.cap_v(90, 104, 164, 'C1 20 pF')
m51.cap_v(280, 104, 164, '')
m51.gnd(90, 164, '')
m51.gnd(280, 164, '')
m51.wire(280, 104, 280, 124)
m51.res_v(200, 140, 188, '')
m51.cap_v(200, 188, 228, 'C4 10 uF')
m51.gnd(200, 228, '')
m51.wire(200, 140, 300, 140)
m51.vcc(560, 188, 'VCC')
m51.wire(540, 188, 560, 188)
m51.note(200, 170, 'R1 10 kΩ', 'c-val')
m51.note(380, 248, 'EA 接高 · C1/C2 各 20 pF · 复位 RC = 100 ms', 'ts')

page(
    'circuit/min-system-51', '基础', ['51', '最小系统', '晶振', '复位', '去耦', 'EA'],
    '51 最小系统的完整电路图：晶振负载电容、上电复位、EA 配置与去耦电容的取值依据。',
    '51 最小系统电路图',
    ['最小系统 = 电源 + 晶振 + 复位 + 芯片配置，少一项就可能“烧进去但不跑”。',
     '11.0592 MHz 晶振能整除常见串口波特率，是 51 项目的常用选择。',
     '复位 RC 与去耦电容的位置比数值更关键：越靠近芯片越好。'],
    [
        ('## 一、完整电路',
         '下面是一张可以直接照着画的最小系统。四个部分各自独立，排查时也能逐块验证：\n\n'
         + m51.render('图 1：51 最小系统：晶振、复位、EA 与去耦', head='电从左上角进来，经芯片右上角回地')
         + '\n\n- **晶振**：11.0592 MHz，两颗 20 pF 负载电容接地；\n'
         '- **复位**：10 kΩ + 10 μF，上电瞬间 RST 保持高电平；\n'
         '- **EA**：接 VCC，使用内部程序存储器；\n'
         '- **去耦**：100 nF 紧贴 VCC/GND 引脚。\n\n'
         + FIG_DECOUP_BANDS + '\n\n'
         '为什么不能只放一个大电容？因为**电容不是理想电容**：引脚和走线带来寄生电感，'
         '超过自谐振频率之后，它的阻抗随频率上升，表现得像个电感，对更高频的噪声就没用了。'
         '容量越大的电容，封装通常也越大，寄生电感越大，自谐振频率越低。\n\n'
         '所以实际做法是**大小搭配**：10 µF 管电源进板处的低频纹波和负载突变，'
         '0.1 µF 贴在每个芯片的电源引脚边上管中频，高速电路再并一个 1 nF 管高频边沿。'
         '51 这种低速芯片，电源入口一个 10 µF 加芯片边上一个 100 nF 就够了。\n\n'
         '> [!IMPORTANT] 位置比容值重要得多\n'
         '> 0.1 µF 贴在引脚旁，和同一个 0.1 µF 放在板子另一头，效果差一个数量级——'
         '> 差别全在「引脚 → 电容 → 地 → 回引脚」这一圈的回路面积上。'
         '> 布线时去耦电容要第一个摆，而不是最后找空位塞进去。'),
        ('## 二、晶振负载电容怎么取',
         '晶振标称的负载电容 CL（常见 12～20 pF）由两颗外接电容串联决定：\n\n'
         '```text\nCL = (C1 × C2) / (C1 + C2) + Cstray\n两颗 20 pF 串联约 10 pF，加上杂散电容约 12～15 pF\n```\n\n'
         '负载电容偏大，振荡频率略低且起振慢；偏小则频率略高。串口波特率严格时才需要细调。'),
        ('## 三、复位时间够不够',
         '复位时间近似 `t ≈ R × C = 10 kΩ × 10 μF = 100 ms`，远大于晶振起振时间。\n\n'
         '如果复位电容太小，晶振还没稳定就结束复位，程序会从不确定状态开始，表现为“有时能跑有时不能”。'),
        ('## 四、上电检查顺序',
         '1. 量 VCC 是否为 5 V（或所用芯片的要求值）；\n'
         '2. 量 RST：上电瞬间为高，几十毫秒后回到低；\n'
         '3. 用示波器看 XTAL 引脚是否有正弦/方波；\n'
         '4. 确认 EA 电平；\n'
         '5. 最后才怀疑程序。'),
    ],
    ('去耦电容不是可选项',
     ['数字电路翻转瞬间需要大电流，去耦电容提供本地电荷池，避免电源跌落。',
      '100 nF 要贴近芯片电源脚，走线越短越好；大电容（10 μF）负责低频。',
      '多块板子调试时，先用示波器看电源纹波，再怀疑软件逻辑。'],
     ('先确认电源再打断点', '超过一半的“程序不跑”源于电源、复位或晶振，而不是代码。')),
    ['EA 引脚悬空', '晶振负载电容缺失', '去耦电容离芯片太远', '复位电容取值过小',
     'TX/RX 没共地却怀疑芯片损坏'],
    [('51 最小系统四个必要部分是什么？',
      '电源与去耦、晶振与负载电容、复位电路、EA 配置与芯片。'),
     ('11.0592 MHz 晶振为什么常用？',
      '它能较精确地分频出常见串口波特率，减少通信误码。'),
     ('10 kΩ 与 10 μF 的复位时间约是多少？',
      '约 100 ms，远大于晶振起振时间，能保证可靠复位。'),
     ('去耦电容为什么要贴近电源引脚？',
      '走线电感会降低高频去耦效果；贴近引脚才能有效抑制芯片翻转时的电源跌落。')],
)

# ============ 4. STM32 最小系统 ============
stm = Schem(vb=(0, 0, 760, 260))
stm.ic(300, 56, 170, 150, 'STM32F103',
       [('L', 'NRST'), ('L', 'BOOT0'), ('L', 'VSSA'), ('R', 'VDD'), ('R', 'VDDA'), ('R', 'PA13'), ('R', 'PA14')])
stm.vcc(560, 96, '3V3')
stm.wire(520, 96, 560, 96)
stm.cap_v(560, 96, 156, '100 nF')
stm.gnd(560, 156, '')
stm.wire(520, 156, 560, 156)
stm.cap_v(620, 96, 156, '10 uF')
stm.wire(560, 96, 620, 96)
stm.wire(560, 156, 620, 156)
stm.res_v(180, 96, 140, 'R1 10 kΩ')
stm.vcc(180, 96, '3V3')
stm.cap_v(180, 140, 188, 'C1 100 nF')
stm.gnd(180, 188, '')
stm.wire(180, 140, 300, 140)
stm.res_v(120, 176, 224, 'R2 10 kΩ')
stm.gnd(120, 224, '')
stm.wire(120, 176, 300, 176)
stm.ic(620, 176, 100, 60, 'SWD', [('L', 'SWDIO'), ('L', 'SWCLK')])
stm.wire(520, 176, 620, 196)
stm.wire(520, 196, 620, 216)
stm.note(380, 248, 'NRST 上拉加电容 · BOOT0 下拉启动主 Flash', 'ts')

page(
    'circuit/stm32-min', '进阶', ['STM32', '最小系统', 'LDO', '去耦', 'BOOT0', 'SWD'],
    'STM32 最小系统与下载接口电路：3.3 V 供电、NRST 复位、BOOT0 启动配置和 SWD 调试连接。',
    'STM32 最小系统与下载电路',
    ['STM32 是 3.3 V 器件，5 V 信号必须经过电平转换才能进 GPIO。',
     'BOOT0=0 从主 Flash 启动；BOOT0=1 进系统 bootloader，串口下载时要用到。',
     'SWD 只需 SWDIO、SWCLK 与共地，但调试口被代码复用后会连不上。'],
    [
        ('## 一、供电与去耦',
         '常见方案是 5 V 经 LDO（如 AMS1117-3.3）降到 3.3 V。LDO 输入输出都要加电容：\n\n'
         + stm.render('图 1：3.3 V 供电、复位、BOOT0 与 SWD 接口', head='电源先稳，再谈配置')
         + '\n\n- 每个 VDD 引脚就近放 100 nF；\n'
         '- 总电源入口放 10 μF；\n'
         '- VDDA 若用于 ADC，建议通过磁珠或电阻隔离模拟电源。'),
        ('## 二、NRST 与 BOOT0',
         'NRST 内部已有上拉，外部常加 100 nF 到 GND 抗干扰；按键复位时把 NRST 接地即可。\n\n'
         'BOOT0 必须通过 10 kΩ 下拉到 GND，才能正常从主 Flash 启动。若要串口下载：\n\n'
         '1. BOOT0 置 1、BOOT1 置 0；\n'
         '2. 复位进入系统 bootloader；\n'
         '3. 下载完成后 BOOT0 回 0，再复位。\n\n'
         + FIG_BOOT_MODE + '\n\n'
         'BOOT 引脚在**复位释放的那一刻**被采样，之后就不再起作用。所以改了 BOOT0 必须复位才生效，'
         '这也是上面第 2 步和第 4 步都要复位的原因。忘了第 4 步的后果很典型：程序下载成功了，'
         '但一断电重上电又进了 bootloader，看起来像「固件没烧进去」。\n\n'
         '> [!CAUTION] BOOT0 千万不要悬空\n'
         '> 它是纯输入、内部没有上下拉。悬空时电平由周围的干扰决定，'
         '> 现象是**有时上电正常、有时进 bootloader 一动不动**，而且换个环境还会变。'
         '> 必须用 10 kΩ 下拉到 GND。这是 STM32 自制板最高频的翻车点之一。\n\n'
         'NRST 这边相对宽容：内部已有上拉，外部只要一个 100 nF 到 GND 抗干扰即可，'
         '按键复位就是把 NRST 对地短一下。**不要在 NRST 上接太大的电容**（比如 10 µF），'
         '那会让复位释放得太慢，调试器连接时可能因为复位时间过长而握手失败。'),
        ('## 三、SWD 接口',
         'SWD 只需要 SWDIO、SWCLK、GND，通常还要接 3.3 V 给调试器参考电平。\n\n'
         '> [!CAUTION] 别把 SWD 引脚复用掉\n> PA13/PA14 默认用于 SWD。若在代码里把它们设成普通 GPIO，调试器会连不上芯片。确实要用时，先预留“按住按键再上电”的恢复路径。'),
        ('## 四、电平兼容',
         'STM32 多数引脚可容忍 5 V（需查具体型号数据手册），但 ADC 引脚绝对不允许超过 VDDA。\n\n'
         '与 5 V 器件通信时：\n\n'
         '- 串口输入串 1 kΩ 电阻限流；\n'
         '- I2C 上拉到 3.3 V 而非 5 V；\n'
         '- 电平转换可用专用芯片或简单的 MOS 电路。'),
    ],
    ('BOOT 引脚别悬空',
     ['BOOT0 悬空时启动模式不确定，表现为“有时能下载有时不能”。',
      '串口下载完忘记把 BOOT0 拉回 0，程序永远不会自动运行。',
      'SWD 下载不需要改 BOOT0，这是它比串口下载省事的地方。'],
     ('先量 3.3 V 再谈通信', '电源纹波大时，ADC 读数和串口通信都会出现难以解释的偶发错误。')),
    ['5 V 直接进 ADC 引脚', 'BOOT0 悬空', 'SWD 引脚被复用为 GPIO', '每个 VDD 没有就近去耦',
     'I2C 上拉到 5 V'],
    [('STM32 的供电电压是多少？',
      '常见 STM32 为 3.3 V；5 V 信号需电平转换，ADC 引脚不能超过 VDDA。'),
     ('BOOT0=0 与 BOOT0=1 分别从哪里启动？',
      'BOOT0=0 从主 Flash 启动；BOOT0=1（配合 BOOT1=0）进入系统 bootloader，可用串口下载。'),
     ('SWD 接口最少需要哪几根线？',
      'SWDIO、SWCLK 与 GND；通常还要接 3.3 V 作为调试器电平参考。'),
     ('为什么每个 VDD 引脚都要就近放 100 nF？',
      '提供本地电荷池、抑制芯片翻转时的电源跌落；走线越短效果越好。')],
)

# ============ 5. 驱动电路 ============
drv = Schem(vb=(0, 0, 760, 250))
drv.note(230, 28, 'Q1 NMOS', 'c-title')
drv.wire(230, 52, 230, 76)
drv.res_h(180, 300, 76, 'R1 1 kΩ')
drv.wire(300, 76, 380, 76)
drv.nmos(380, 130, '')
drv.wire(380, 76, 380, 104)
drv.gnd(380, 196, '')
drv.wire(380, 156, 380, 196)
drv.res_v(300, 156, 196, 'R2 10 kΩ')
drv.wire(300, 156, 380, 156)
drv.wire(300, 196, 380, 196)
drv.vcc(540, 60, 'VCC 12V')
drv.wire(540, 60, 540, 90)
drv.add('<rect class="c-sym" x="522" y="90" width="36" height="42" rx="4"/>')
drv.text(540, 114, '线圈', 'c-val')
drv.wire(540, 132, 540, 156)
drv.wire(540, 156, 402, 156)
drv.diode_up(620, 60, 156, 'D1 续流')
drv.wire(540, 60, 620, 60)
drv.wire(620, 156, 540, 156)
drv.note(380, 224, 'R1 抑尖峰 · R2 保关断 · D1 吸收反电动势', 'ts')

page(
    'circuit/driver', '进阶', ['驱动电路', 'MOS管', '三极管', '继电器', '续流二极管', 'PID'],
    '用 MOS 管驱动继电器与电机的低边开关电路：栅极电阻、下拉电阻与续流二极管的取值依据。',
    '继电器与电机驱动电路',
    ['IO 不能直接驱动继电器或电机，必须用三极管/MOS 做低边开关。',
     '感性负载断电时会产生反向高压，必须加续流二极管吸收。',
     '栅极串小电阻抑制尖峰，栅极下拉保证关断状态明确。'],
    [
        ('## 一、低边开关电路',
         '低边开关是指开关接在负载与 GND 之间：负载一端接 VCC，另一端接 MOS 漏极，源极接地。\n\n'
         + drv.render('图 1：NMOS 低边驱动继电器，D1 为续流二极管', head='MCU 只负责给栅极一个小电流')
         + '\n\n- **R1 1 kΩ**：栅极串阻，限制充放电尖峰；\n'
         '- **R2 10 kΩ**：栅极下拉，MCU 未就绪时管子的确关断；\n'
         '- **D1**：线圈断电时的能量回路，方向是阴极接 VCC。'),
        ('## 二、栅极电阻怎么算',
         '栅极电阻主要影响开关速度与 EMI，不是决定导通电流的关键。\n\n'
         '```text\n栅极驱动电流 ≈ (Vio - Vgs(th)) / R1\n3.3 V 逻辑、R1 = 1 kΩ 时约 1～2 mA，IO 完全承受得住\n```\n\n'
         '阻值太大开关变慢、MOS 发热；太小则边沿过陡、EMI 变大。1 kΩ 是常用起点。'),
        ('## 三、续流二极管为什么必须加',
         '继电器线圈是电感，电流不能突变。断电瞬间线圈会产生反向电压，可能击穿 MOS。\n\n'
         '续流二极管并联在线圈两端，阴极接 VCC、阳极接 MOS 漏极：断电时电流经二极管形成回路，电压被钳在约 0.7 V。\n\n'
         '> [!CAUTION] 极性接反会短路\n> 二极管接反相当于直接把 VCC 通过二极管接到 MOS，上电就短路。焊接后务必用万用表二极管档确认方向。\n\n'
         + FIG_FLYBACK + '\n\n'
         '为什么会有尖峰，用电感的基本关系就能看出来：$u = L\\,\\mathrm{d}i/\\mathrm{d}t$。'
         'MOS 关断时电流在微秒级甚至纳秒级内归零，`di/dt` 极大，于是 `u` 可以轻松冲到几十上百伏。'
         '一只 30 V 耐压的 MOS 遇到这种尖峰，一次就可能击穿。\n\n'
         '加上续流二极管后，电流在线圈和二极管组成的回路里继续流，慢慢被线圈电阻消耗掉，'
         '漏极电压被钳在 `VCC + 0.7 V`。代价是**释放变慢**——继电器断开时间会延长几毫秒。\n\n'
         '| 方案 | 钳位电压 | 释放速度 | 适用 |\n| --- | --- | --- | --- |\n'
         '| 只用二极管 | VCC + 0.7 V | 最慢 | 普通继电器，最常见 |\n'
         '| 二极管串电阻 | VCC + I·R | 中等 | 需要快一点的场合 |\n'
         '| TVS / 齐纳 | 钳到指定电压 | 快 | 高速开关、对释放时间敏感 |\n\n'
         '> [!TIP] 二极管选型按两个数\n'
         '> 耐压要大于 VCC 的两倍（12 V 系统选 1N4148 的 100 V 或 1N4007 的 1000 V 都行），'
         '> 正向电流要大于线圈工作电流。开关频率高时还要选快恢复二极管，'
         '> 1N4007 的反向恢复时间有几微秒，PWM 驱动电机时太慢，应该用肖特基或快恢复管。'),
        ('## 四、驱动直流电机',
         '电机与继电器类似，但要考虑正反转，通常用 H 桥（如 L298N、TB6612）。\n\n'
         '- PWM 控制速度，方向引脚控制 H 桥对角线导通；\n'
         '- 换向时必须先刹车再反向，避免瞬间大电流；\n'
         '- 电机电源与 MCU 电源共地，但走线分开。'),
    ],
    ('感性负载的伤害发生在断电瞬间',
     ['闭合时一切正常，断开时才是考验；续流二极管保护的是开关管。',
      'MOS 选型看 Vds 耐压与 Id 电流，至少留 2 倍余量。',
      '继电器触点iov 也有寿命限制，频繁通断要选固态继电器。'],
     ('先接二极管再上电', '线圈类负载的极性错误往往在第一次断电时就损坏器件。')),
    ['IO 直接驱动继电器', '续流二极管接反', '栅极悬空没有下拉', 'MOS 耐压余量不足',
     '电机电源与 MCU 不共地'],
    [('低边开关是什么意思？',
      '开关接在负载与 GND 之间；负载一端接电源，另一端由 MOS/三极管控制接地。'),
     ('续流二极管的作用是什么？',
      '为感性负载断电时的电流提供回路，把反向电压钳位，保护开关管不被击穿。'),
     ('栅极串 1 kΩ 电阻的作用是什么？',
      '限制栅极充放电尖峰、抑制 EMI 与振荡；阻值过大会让开关变慢、MOS 发热。'),
     ('为什么栅极要加下拉电阻？',
      'MCU 未初始化或引脚悬空时明确关断 MOS，避免误导通。')],
)

# ============ 6. 传感器接口 ============
sensor = Schem(vb=(0, 0, 760, 250))
sensor.vcc(120, 48, 'VCC 3V3')
sensor.res_v(120, 48, 100, 'Rp 4.7 kΩ')
sensor.wire(120, 100, 120, 130)
sensor.add('<rect class="c-ic" x="84" y="130" width="72" height="56" rx="7"/>')
sensor.text(120, 152, '传感器', 'c-title')
sensor.text(120, 172, '开漏输出', 'c-val')
sensor.gnd(120, 186, '')
sensor.wire(120, 100, 300, 100)
sensor.res_h(300, 420, 100, 'R 1 kΩ')
sensor.cap_v(460, 100, 160, 'C 100 nF')
sensor.wire(420, 100, 460, 100)
sensor.gnd(460, 160, '')
sensor.wire(460, 100, 620, 100)
sensor.ic(600, 130, 100, 56, 'MCU ADC', [('L', 'IN')])
sensor.wire(620, 100, 620, 130)
sensor.note(250, 210, '上拉 + RC 低通：既保证高电平，又滤掉毛刺', 'ts')

page(
    'circuit/sensor-interface', '进阶', ['传感器', '上拉电阻', 'RC滤波', '电平转换', '保护'],
    '传感器接口的四个实用电路：开漏上拉、RC 低通、电阻分压电平转换与输入保护。',
    '传感器接口与保护电路',
    ['开漏/开集输出的传感器必须外接上拉，否则永远读不到高电平。',
     'RC 低通放在 ADC 输入端，能滤掉毛刺并给采样电容提供低阻源。',
     '电平转换与保护决定接口在现场环境下能不能长期稳定。'],
    [
        ('## 一、开漏输出与上拉',
         '很多传感器（I2C 器件、报警输出、霍尔开关）采用开漏输出：只能主动拉低，高电平靠上拉。\n\n'
         + sensor.render('图 1：开漏传感器上拉后经 RC 低通进入 ADC', head='上拉负责电平，RC 负责信号质量')
         + '\n\n上拉电阻取值：\n\n'
         '```text\nRp 太小 → 电流大、功耗高，且从机拉低困难\nRp 太大 → 上升沿慢，高速通信时读取错误\nI2C 100 kHz 常用 4.7 kΩ，400 kHz 常用 2.2 kΩ\n```'),
        ('## 二、RC 低通截止频率',
         '图 1 中 R=1 kΩ、C=100 nF：\n\n'
         '```text\nfc = 1 / (2πRC) ≈ 1.6 kHz\n```\n\n'
         '传感器是慢变化量（温度、光照）时，1 kHz 左右的带宽足够；若是振动等高频信号，就要减小 C。\n\n'
         '> [!TIP] RC 还有第二个作用\n> ADC 采样瞬间需要从信号源快速充电。电容提供瞬时电荷，相当于降低了源阻抗。'),
        ('## 三、电平转换实例',
         '5 V 传感器接到 3.3 V MCU 的 ADC：用两个电阻分压。\n\n'
         '```text\n5 V → R1 2 kΩ → 节点 → R2 3.3 kΩ → GND\n节点电压 = 5 × 3.3 / (2 + 3.3) ≈ 3.11 V  （安全）\n```\n\n'
         '若传感器输出是数字信号，改用 MOS 电平转换电路；分压只适合模拟量或低速信号。\n\n'
         + FIG_LEVEL_SHIFT + '\n\n'
         '分压为什么只能做低速：R1 和 R2 的并联电阻，加上后级输入电容和走线电容，构成一个低通。'
         '按上面的 2 kΩ 和 3.3 kΩ 算：\n\n'
         '```text\n'
         'R_并 = 2k ∥ 3.3k ≈ 1.24 kΩ\n'
         '后级输入电容 + 走线电容按 20 pF 估\n'
         'f_c = 1 / (2π × 1240 × 20p) ≈ 6.4 MHz\n'
         '```\n'
         '看起来够快？但要让方波边沿基本不变形，信号频率得比 f_c 低一个数量级以上，'
         '也就是**几百 kHz 以内**。拿它接 SPI 时钟（动辄几 MHz）就会发现波形变成了圆角三角，'
         '接收端采样全错。\n\n'
         '双向总线（I2C）更是分压做不到的：SDA 两端都可能拉低，分压网络没有方向概念。'
         '这种场合只能用 **NMOS 双向电平转换**：一只 N 沟道 MOS，栅极接低压侧电源，'
         '源极接低压侧、漏极接高压侧，两边各自上拉。它利用 MOS 的体二极管实现双向，'
         '是 I2C 跨电平的标准做法。\n\n'
         '> [!WARNING] 先查引脚是不是 5V 容忍\n'
         '> 有些 3.3 V MCU 的部分引脚标了「5V tolerant」，可以直接接 5 V 信号，不用转换电路。'
         '> 但**模拟输入（ADC）和部分特殊功能引脚通常不容忍**，接上去会损坏。'
         '> 动手前先在数据手册的引脚表里确认这一列。'),
        ('## 四、输入保护',
         '现场接线可能接错、浪涌或带静电。最小保护：\n\n'
         '- 串联 1 kΩ 电阻限制故障电流；\n'
         '- 对电源与地各接一个肖特基钳位二极管；\n'
         '- 长线加 TVS 管吸收浪涌。\n\n'
         'GPIO 内部钳位二极管电流很小，不能替代外部保护。'),
    ],
    ('上拉电阻也是功耗源',
     ['低电平时电流 = VCC / Rp；4.7 kΩ 在 3.3 V 下约 0.7 mA。',
      '电池供电且传感器长期输出低电平时，要重新评估 Rp 或改用MOS 上拉。',
      'RC 低通的电容越大，信号延迟越明显；采样率与截止频率要匹配。'],
     ('先量上升沿再调软件', '通信不稳定时，用示波器看 SDA/SCL 上升沿是否过缓，比改协议参数有效。')),
    ['开漏输出不接上拉', '上拉电阻接到 5 V 而 MCU 是 3.3 V', 'RC 电容过大导致响应迟钝',
     'ADC 前不串电阻直接接长线', '依赖 GPIO 内部钳位做浪涌保护'],
    [('开漏输出为什么必须上拉？',
      '开漏只能主动拉低，高电平靠外部上拉电阻产生；没有上拉时引脚悬空。'),
     ('R=1 kΩ、C=100 nF 的 RC 截止频率约多少？',
      'fc = 1/(2πRC) ≈ 1.6 kHz，适合温度、光照等慢变化信号。'),
     ('5 V 模拟信号接 3.3 V ADC 如何分压？',
      '例如 R1=2 kΩ、R2=3.3 kΩ，节点约 3.11 V；同时串电阻限流保护。'),
     ('为什么 GPIO 内部钳位二极管不能替代外部保护？',
      '内部钳位二极管承受能力很弱，浪涌或错接时容易损坏；需要外部限流电阻、肖特基或 TVS。')],
)

print('circuit pages done')
