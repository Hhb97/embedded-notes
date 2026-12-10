#!/usr/bin/env python3
"""生成「从这里开始」与「51 单片机」共 7 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只画单行方块流程图）。
# 规范见 WRITING_GUIDE.md：figure 内不能有空行，svg 不写 width/height，颜色只用 class。
# SVG 文本里的 < 和 & 必须写成实体，否则不是合法 XML。
FIG_LAYERS = '''<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：嵌入式的四层模型，学习与排查都从最底层开始">
<text class="th" x="380" y="30" text-anchor="middle">四层模型：学习顺序和排查顺序其实是同一个</text>
<rect class="b5" x="120" y="52" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="71" text-anchor="middle" dominant-baseline="middle">应用层：业务逻辑、状态机</text>
<rect class="b3" x="120" y="96" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="115" text-anchor="middle" dominant-baseline="middle">驱动层：把外设包成函数</text>
<rect class="b2" x="120" y="140" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="159" text-anchor="middle" dominant-baseline="middle">寄存器层：地址与位</text>
<rect class="b1" x="120" y="184" width="520" height="38" rx="9"/>
<text class="tb" x="380" y="203" text-anchor="middle" dominant-baseline="middle">硬件层：电源、时钟、引脚</text>
<text class="ts" x="90" y="46" text-anchor="middle">① 学习顺序</text>
<line class="la" x1="90" y1="214" x2="90" y2="58" marker-end="url(#arr-a)"/>
<text class="ts" x="670" y="46" text-anchor="middle">② 排查顺序</text>
<line class="la" x1="670" y1="214" x2="670" y2="58" marker-end="url(#arr-a)"/>
<rect class="bg" x="40" y="236" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="254" text-anchor="middle" dominant-baseline="middle">两个顺序都是从下往上：先确认电源和时钟，再谈寄存器，最后才怀疑业务逻辑</text>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">初学者最常犯的错，是一上来就改应用层代码，而问题出在最底下那一层</text>
</svg>
<figcaption>图 2：四层模型。学的时候自下而上搭，查问题的时候也自下而上排除</figcaption>
</figure>'''

FIG_BITOPS = '''<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：四种位操作分别只影响目标位，其余位保持不变">
<text class="th" x="380" y="30" text-anchor="middle">四个位操作，各自只动一位</text>
<text class="ts" x="110" y="98" dominant-baseline="middle">x = 0xA5</text>
<text class="ts" x="198" y="58" text-anchor="middle">b7</text>
<rect class="b1" x="170" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="198" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="260" y="58" text-anchor="middle">b6</text>
<rect class="b1" x="232" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="260" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="322" y="58" text-anchor="middle">b5</text>
<rect class="b1" x="294" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="322" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="384" y="58" text-anchor="middle">b4</text>
<rect class="b1" x="356" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="384" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="446" y="58" text-anchor="middle">b3</text>
<rect class="b1" x="418" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="446" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="508" y="58" text-anchor="middle">b2</text>
<rect class="b1" x="480" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="508" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="570" y="58" text-anchor="middle">b1</text>
<rect class="b1" x="542" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="570" y="88" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="632" y="58" text-anchor="middle">b0</text>
<rect class="b1" x="604" y="70" width="56" height="34" rx="6"/>
<text class="tm" x="632" y="88" text-anchor="middle" dominant-baseline="middle">1</text>
<rect class="b2" x="60" y="134" width="320" height="58" rx="9"/>
<text class="tb" x="84" y="158" dominant-baseline="middle">置位</text>
<text class="tm" x="134" y="158" dominant-baseline="middle">x |= (1&lt;&lt;3)</text>
<text class="ts" x="220" y="180" text-anchor="middle" dominant-baseline="middle">b3 变 1，其余七位不动</text>
<rect class="b4" x="400" y="134" width="320" height="58" rx="9"/>
<text class="tb" x="424" y="158" dominant-baseline="middle">清位</text>
<text class="tm" x="474" y="158" dominant-baseline="middle">x &amp;= ~(1&lt;&lt;5)</text>
<text class="ts" x="560" y="180" text-anchor="middle" dominant-baseline="middle">b5 变 0，其余七位不动</text>
<rect class="b3" x="60" y="204" width="320" height="58" rx="9"/>
<text class="tb" x="84" y="228" dominant-baseline="middle">翻转</text>
<text class="tm" x="134" y="228" dominant-baseline="middle">x ^= (1&lt;&lt;0)</text>
<text class="ts" x="220" y="250" text-anchor="middle" dominant-baseline="middle">b0 取反，其余七位不动</text>
<rect class="b5" x="400" y="204" width="320" height="58" rx="9"/>
<text class="tb" x="424" y="228" dominant-baseline="middle">判位</text>
<text class="tm" x="474" y="228" dominant-baseline="middle">if (x &amp; (1&lt;&lt;7))</text>
<text class="ts" x="560" y="250" text-anchor="middle" dominant-baseline="middle">只读不改，b7 为 1 则成立</text>
<rect class="bg" x="40" y="276" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="294" text-anchor="middle" dominant-baseline="middle">错误写法 x = 0x08 会把另外七位一起清掉，而这七位可能正控制着别的外设</text>
<text class="ts" x="380" y="312" text-anchor="middle" dominant-baseline="middle">改寄存器永远是「读—改—写」：用 |= &amp;= ^= ，而不是 =</text>
</svg>
<figcaption>图 2：四种位操作与它们各自影响的位。记住它们，驱动代码就写掉一大半</figcaption>
</figure>'''

FIG_POWERUP = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：上电时序，复位必须等晶振稳定后才释放">
<text class="th" x="380" y="30" text-anchor="middle">上电那几十毫秒里发生了什么</text>
<text class="ts" x="40" y="76" dominant-baseline="middle">VCC</text>
<line class="l" x1="120" y1="96" x2="140" y2="96"/>
<line class="l" x1="140" y1="96" x2="200" y2="56"/>
<line class="l" x1="200" y1="56" x2="660" y2="56"/>
<text class="ts" x="40" y="130" dominant-baseline="middle">晶振</text>
<rect class="bg" x="120" y="114" width="120" height="32" rx="7"/>
<text class="ts" x="180" y="130" text-anchor="middle" dominant-baseline="middle">未起振</text>
<rect class="b2" x="240" y="114" width="420" height="32" rx="7"/>
<text class="ts" x="450" y="130" text-anchor="middle" dominant-baseline="middle">稳定振荡</text>
<text class="ts" x="40" y="186" dominant-baseline="middle">RST</text>
<line class="l" x1="120" y1="206" x2="140" y2="206"/>
<line class="l" x1="140" y1="206" x2="140" y2="166"/>
<line class="l" x1="140" y1="166" x2="420" y2="166"/>
<line class="l" x1="420" y1="166" x2="420" y2="206"/>
<line class="l" x1="420" y1="206" x2="660" y2="206"/>
<text class="ts" x="40" y="250" dominant-baseline="middle">PC</text>
<line class="ld" x1="120" y1="250" x2="420" y2="250"/>
<text class="ts" x="270" y="242" text-anchor="middle">不确定</text>
<line class="l" x1="420" y1="250" x2="660" y2="250"/>
<text class="ts" x="545" y="242" text-anchor="middle">从 0000H 开始执行</text>
<line class="ld" x1="240" y1="54" x2="240" y2="262"/>
<text class="ts" x="240" y="48" text-anchor="middle">晶振起振</text>
<line class="ld" x1="420" y1="54" x2="420" y2="262"/>
<text class="ts" x="420" y="48" text-anchor="middle">复位释放</text>
<rect class="bg" x="40" y="274" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="292" text-anchor="middle" dominant-baseline="middle">复位必须等到晶振稳定起振之后才释放，否则 CPU 从不确定状态开始跑</text>
<text class="ts" x="380" y="310" text-anchor="middle" dominant-baseline="middle">现象是「有时能跑、有时不能」——RC 取大些，10 µF + 10 kΩ 约 100 ms</text>
</svg>
<figcaption>图 2：上电时序。三件套不是并列关系，而是有先后的——这决定了复位电路该取多大</figcaption>
</figure>'''

FIG_IRQ_TIMING = '''<figure class="fig">
<svg viewBox="0 0 760 420" class="dg" role="img" aria-label="图 2：定时器溢出到进入中断服务程序的时间轴">
<text class="th" x="380" y="30" text-anchor="middle">从溢出到进中断，中间还隔着几个机器周期</text>
<text class="ts" x="40" y="160" dominant-baseline="middle">计数值</text>
<line class="l" x1="140" y1="200" x2="380" y2="110"/>
<line class="ld" x1="380" y1="110" x2="380" y2="200"/>
<line class="l" x1="380" y1="200" x2="620" y2="110"/>
<text class="ts" x="150" y="214">装入 65536−1000</text>
<text class="ts" x="40" y="246" dominant-baseline="middle">TF0</text>
<line class="l" x1="140" y1="256" x2="380" y2="256"/>
<line class="l" x1="380" y1="256" x2="380" y2="226"/>
<line class="l" x1="380" y1="226" x2="470" y2="226"/>
<line class="l" x1="470" y1="226" x2="470" y2="256"/>
<line class="l" x1="470" y1="256" x2="660" y2="256"/>
<text class="ts" x="424" y="216" text-anchor="middle">硬件置 1</text>
<text class="ts" x="40" y="291" dominant-baseline="middle">执行</text>
<rect class="bg" x="140" y="276" width="240" height="30" rx="7"/>
<text class="ts" x="260" y="291" text-anchor="middle" dominant-baseline="middle">主循环</text>
<rect class="b4" x="380" y="276" width="90" height="30" rx="7"/>
<text class="ts" x="425" y="291" text-anchor="middle" dominant-baseline="middle">当前指令</text>
<rect class="b1" x="470" y="276" width="190" height="30" rx="7"/>
<text class="ts" x="565" y="291" text-anchor="middle" dominant-baseline="middle">ISR：重装初值 + 置标志</text>
<line class="ld" x1="380" y1="92" x2="380" y2="316"/>
<text class="ts" x="380" y="84" text-anchor="middle">溢出瞬间</text>
<line class="ld" x1="470" y1="92" x2="470" y2="316"/>
<text class="ts" x="470" y="84" text-anchor="middle">进入 ISR</text>
<line class="la" x1="380" y1="332" x2="470" y2="332"/>
<text class="ts" x="425" y="348" text-anchor="middle">响应延迟 1~8 个机器周期</text>
<rect class="bg" x="40" y="360" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="378" text-anchor="middle" dominant-baseline="middle">模式 1 不会自动重装，ISR 里漏装初值，从第二次起周期就完全错了</text>
<text class="ts" x="380" y="396" text-anchor="middle" dominant-baseline="middle">中断响应不是瞬时的：要等当前指令执行完，所以定时精度带几个机器周期的抖动</text>
</svg>
<figcaption>图 2：溢出、置标志、响应、重装四件事发生在不同时刻，定时误差就藏在这几段里</figcaption>
</figure>'''

FIG_UART_FRAME = '''<figure class="fig">
<svg viewBox="0 0 760 270" class="dg" role="img" aria-label="图 2：一帧 8N1 UART 数据的位时序与采样点">
<text class="th" x="380" y="30" text-anchor="middle">一帧 8N1：起始位 + 8 个数据位 + 停止位</text>
<text class="ts" x="100" y="86" text-anchor="end">空闲高</text>
<line class="l" x1="106" y1="90" x2="140" y2="90"/>
<line class="l" x1="140" y1="90" x2="140" y2="130"/>
<line class="l" x1="140" y1="130" x2="196" y2="130"/>
<line class="l" x1="196" y1="130" x2="196" y2="90"/>
<line class="l" x1="196" y1="90" x2="252" y2="90"/>
<line class="l" x1="252" y1="90" x2="252" y2="130"/>
<line class="l" x1="252" y1="130" x2="476" y2="130"/>
<line class="l" x1="476" y1="130" x2="476" y2="90"/>
<line class="l" x1="476" y1="90" x2="532" y2="90"/>
<line class="l" x1="532" y1="90" x2="532" y2="130"/>
<line class="l" x1="532" y1="130" x2="588" y2="130"/>
<line class="l" x1="588" y1="130" x2="588" y2="90"/>
<line class="l" x1="588" y1="90" x2="700" y2="90"/>
<text class="ts" x="168" y="150" text-anchor="middle">起始</text>
<text class="ts" x="224" y="150" text-anchor="middle">D0</text>
<text class="ts" x="280" y="150" text-anchor="middle">D1</text>
<text class="ts" x="336" y="150" text-anchor="middle">D2</text>
<text class="ts" x="392" y="150" text-anchor="middle">D3</text>
<text class="ts" x="448" y="150" text-anchor="middle">D4</text>
<text class="ts" x="504" y="150" text-anchor="middle">D5</text>
<text class="ts" x="560" y="150" text-anchor="middle">D6</text>
<text class="ts" x="616" y="150" text-anchor="middle">D7</text>
<text class="ts" x="672" y="150" text-anchor="middle">停止</text>
<circle class="bf" cx="224" cy="90" r="4"/>
<circle class="bf" cx="280" cy="130" r="4"/>
<circle class="bf" cx="336" cy="130" r="4"/>
<circle class="bf" cx="392" cy="130" r="4"/>
<circle class="bf" cx="448" cy="130" r="4"/>
<circle class="bf" cx="504" cy="130" r="4"/>
<circle class="bf" cx="560" cy="90" r="4"/>
<circle class="bf" cx="616" cy="130" r="4"/>
<line class="la" x1="140" y1="172" x2="196" y2="172"/>
<text class="ts" x="168" y="188" text-anchor="middle">1 位时间</text>
<text class="ts" x="380" y="192" text-anchor="middle">实心点是采样时刻：落在每一位的正中间</text>
<rect class="bg" x="40" y="206" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="224" text-anchor="middle" dominant-baseline="middle">9600 bps 时每位 104 µs，一帧 10 位约 1.04 ms</text>
<text class="ts" x="380" y="242" text-anchor="middle" dominant-baseline="middle">先发最低位 D0，和人读二进制的顺序相反——看逻辑分析仪时最容易在这里看反</text>
</svg>
<figcaption>图 2：8N1 的一帧（这里发的是 0x41）。采样点在位中心，所以双方波特率差到 ±5% 就会采错位</figcaption>
</figure>'''

FIG_SCAN_GHOST = '''<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：动态扫描中鬼影是怎么产生的">
<text class="th" x="380" y="30" text-anchor="middle">鬼影：切位选的时候段线还亮着</text>
<text class="ts" x="40" y="86" dominant-baseline="middle">正确</text>
<rect class="b1" x="140" y="56" width="160" height="28" rx="7"/>
<text class="ts" x="220" y="70" text-anchor="middle" dominant-baseline="middle">位选 1</text>
<rect class="b1" x="320" y="56" width="160" height="28" rx="7"/>
<text class="ts" x="400" y="70" text-anchor="middle" dominant-baseline="middle">位选 2</text>
<rect class="b2" x="150" y="92" width="140" height="28" rx="7"/>
<text class="ts" x="220" y="106" text-anchor="middle" dominant-baseline="middle">段数据 1</text>
<rect class="b2" x="330" y="92" width="140" height="28" rx="7"/>
<text class="ts" x="400" y="106" text-anchor="middle" dominant-baseline="middle">段数据 2</text>
<text class="ta" x="500" y="100" dominant-baseline="middle">切换瞬间段线是灭的</text>
<text class="ts" x="40" y="186" dominant-baseline="middle">错误</text>
<rect class="b1" x="140" y="156" width="160" height="28" rx="7"/>
<text class="ts" x="220" y="170" text-anchor="middle" dominant-baseline="middle">位选 1</text>
<rect class="b1" x="320" y="156" width="160" height="28" rx="7"/>
<text class="ts" x="400" y="170" text-anchor="middle" dominant-baseline="middle">位选 2</text>
<rect class="b4" x="150" y="192" width="320" height="28" rx="7"/>
<text class="ts" x="310" y="206" text-anchor="middle" dominant-baseline="middle">段数据一直有效</text>
<line class="ld" x1="300" y1="148" x2="300" y2="228"/>
<text class="ts" x="300" y="244" text-anchor="middle">位 2 被位 1 的段数据点亮 → 鬼影</text>
<rect class="bg" x="40" y="258" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="276" text-anchor="middle" dominant-baseline="middle">顺序必须是：关段 → 切位选 → 送新段数据 → 开段</text>
<text class="ts" x="380" y="294" text-anchor="middle" dominant-baseline="middle">整屏 50~100 Hz，8 位数码管每位分到 1.25~2.5 ms，低于 50 Hz 肉眼就能看出闪</text>
</svg>
<figcaption>图 2：鬼影不是硬件坏了，是段线在位选切换的那一小段时间里没关</figcaption>
</figure>'''

FIG_QUASI_IO = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：51 准双向 IO 的弱上拉与强下拉结构">
<text class="th" x="380" y="30" text-anchor="middle">准双向 IO：强下拉配弱上拉</text>
<line class="l" x1="260" y1="58" x2="430" y2="58"/>
<text class="ts" x="254" y="62" text-anchor="end">VCC</text>
<line class="l" x1="345" y1="58" x2="345" y2="76"/>
<rect class="b1" x="300" y="76" width="90" height="34" rx="7"/>
<text class="ts" x="345" y="93" text-anchor="middle" dominant-baseline="middle">弱上拉</text>
<text class="ts" x="400" y="93" dominant-baseline="middle">数十 kΩ</text>
<line class="l" x1="345" y1="110" x2="345" y2="146"/>
<circle class="bf" cx="345" cy="146" r="4"/>
<line class="l" x1="345" y1="146" x2="500" y2="146"/>
<rect class="b3" x="500" y="128" width="110" height="36" rx="7"/>
<text class="ts" x="555" y="146" text-anchor="middle" dominant-baseline="middle">引脚 P1.x</text>
<line class="l" x1="345" y1="146" x2="345" y2="164"/>
<rect class="b4" x="300" y="164" width="90" height="34" rx="7"/>
<text class="ts" x="345" y="181" text-anchor="middle" dominant-baseline="middle">强下拉</text>
<text class="ts" x="400" y="181" dominant-baseline="middle">导通阻抗很低</text>
<line class="la" x1="196" y1="181" x2="296" y2="181" marker-end="url(#arr-a)"/>
<text class="ts" x="190" y="185" text-anchor="end">锁存器 D</text>
<line class="l" x1="345" y1="198" x2="345" y2="222"/>
<line class="l" x1="320" y1="222" x2="370" y2="222"/>
<line class="l" x1="328" y1="228" x2="362" y2="228"/>
<line class="l" x1="336" y1="234" x2="354" y2="234"/>
<line class="la" x1="555" y1="128" x2="555" y2="104" marker-end="url(#arr-a)"/>
<rect class="b2" x="500" y="68" width="110" height="34" rx="7"/>
<text class="ts" x="555" y="85" text-anchor="middle" dominant-baseline="middle">读引脚</text>
<rect class="bg" x="40" y="248" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="266" text-anchor="middle" dominant-baseline="middle">写 0：强下拉导通，能灌十几 mA——所以 LED 普遍接成低电平点亮</text>
<text class="ts" x="380" y="284" text-anchor="middle" dominant-baseline="middle">写 1：只剩弱上拉，拉电流只有几十 µA——这也是读输入前必须先写 1 的原因</text>
</svg>
<figcaption>图 2：准双向 IO 的内部结构。上下两条通路的能力差了两个数量级，很多习惯做法都由此而来</figcaption>
</figure>'''

write(
    'start/roadmap', '基础', ['学习路线', '工具链', '51', 'STM32', '单片机'],
    '一条从 51 到 STM32 的嵌入式学习路线：先建立时序与寄存器的直觉，再补外设、中断、RTOS 与工程化，最后落到三个小项目。',
    '学习路线与工具链',
    ['先用 51 把「程序在硬件上怎么跑」看透，再用 STM32 学现代 MCU 的时钟树、HAL、DMA 与 RTOS。',
     '每篇都按「解决什么问题 → 最小可用写法 → 原理图/时序图 → 常见坑 → 自测题」展开。',
     '不追芯片型号：寄存器名字会变，时序、中断、总线与调试方法不会变。'],
    [
        ('## 一、为什么从 51 开始',
         '51 的资源少、结构直观：一个内核、几个 IO、两个定时器、一个串口。你能把每一根线、每一个寄存器都对应到代码上。'
         '在这个阶段建立的概念——**时序、寄存器、中断、时钟**——在 STM32 上只是规模变大，本质没有变。\n\n'
         '如果直接上手 STM32，HAL 库会替你做太多事：引脚初始化、时钟使能、中断注册都藏在函数调用里。出问题时你不知道该看原理图、看寄存器，还是看库配置。\n\n'
         + FIG_LAYERS + '\n\n'
         '把嵌入式切成四层，学习路线和排查路线就都清楚了。\n\n'
         '**学的时候自下而上搭。** 不知道引脚上实际是几伏，就看不懂寄存器那一位为什么要置 1；'
         '不知道寄存器怎么回事，就只能把 HAL 函数当咒语背。51 的价值在于它的四层叠得很薄，'
         '你能一眼看到底。\n\n'
         '**查问题的时候也自下而上排除。** 「灯不亮」这句话在四层上有四种原因：电源没到位、'
         '时钟没使能、寄存器配错、逻辑压根没走到那一行。初学者最常犯的错是一上来就改应用层代码，'
         '改了半天发现是晶振没起振。\n\n'
         '这条习惯值得从第一天养成：**先量电压，再看时钟，然后读寄存器，最后才怀疑自己的代码。**'),
        ('## 二、四个学习阶段',
         '| 阶段 | 内容 | 你能做到什么 |\n| --- | --- | --- |\n'
         '| ① 打底 | C 语言与硬件基础、51 最小系统 | 看懂原理图，点亮 LED，读出按键 |\n'
         '| ② 核心 | 51 定时器、中断、串口、总线 | 写出非阻塞程序，和 PC 通信 |\n'
         '| ③ STM32 | 时钟树、GPIO、NVIC、定时器、DMA、ADC | 用现代 MCU 做多外设项目 |\n'
         '| ④ 工程 | RTOS、调试工具、构建与 Bootloader | 定位现场问题，做出可维护的固件 |\n\n'
         '这四段的难度不是均匀的。真正卡人的是 **① 到 ② 的那道坎**：从「写一段代码让灯亮」'
         '变成「让好几件事同时进行而互不干扰」。具体表现就是能不能戒掉 `delay_ms()`——'
         '用阻塞延时时，程序只能一件事做完再做下一件；改用定时器 tick 加状态机之后，'
         '串口、按键、显示才能真正并行。这一步没迈过去，后面学 RTOS 只会觉得「概念都懂，不知道用来干嘛」。\n\n'
         '**② 到 ③ 换芯片反而是最轻松的一段。** STM32 外设多、寄存器多，但套路和 51 一模一样：'
         '使能时钟 → 配置引脚 → 配置外设 → 开中断。新增的主要是三件事：时钟树（51 只有一个晶振，'
         'STM32 要自己把 8 MHz 倍频到 72 MHz）、NVIC（优先级和抢占）、DMA（让外设自己搬数据）。\n\n'
         '**③ 到 ④ 是从「能跑」到「能交付」。** 这一段学的东西和芯片没什么关系：'
         '怎么在现场没有调试器的情况下定位问题、怎么保证升级到一半断电不变砖、'
         '怎么让别人（包括三个月后的自己）看得懂这份代码。\n\n'
         '> [!WARNING] 不要跳过第二阶段\n'
         '> 最常见的弯路是在 51 上只点了个灯就急着换 STM32。结果是外设会配了，'
         '> 但程序结构还是一串 `delay`，一加功能就互相打架。非阻塞的思维只能在资源少的板子上练出来——'
         '> 51 的两个定时器逼着你想清楚每件事到底需要多快。'),
        ('## 三、工具链先备齐',
         '- **编译与烧录**：51 用 Keil C51 或 SDCC，STM32 用 Keil MDK / VSCode + PlatformIO。\n'
         '- **版本管理**：从第一天就用 Git。固件工程里最能救命的不是备份，而是能 diff 的配置改动。\n\n'
         '测量工具不必一次买齐，但要知道**每件工具只能回答哪一类问题**：\n\n'
         '| 工具 | 回答什么问题 | 典型发现 | 价位 |\n| --- | --- | --- | --- |\n'
         '| 万用表 | 通不通、几伏 | 3.3V 实测只有 2.8V；某根线虚焊不通 | 几十元，必备 |\n'
         '| 逻辑分析仪 | 数字时序对不对 | I2C 从机没回 ACK；波特率差了 5% | 一两百元，强烈建议 |\n'
         '| 示波器 | 波形长什么样 | 上升沿软塌、电源纹波 200 mV、晶振没起振 | 上千元，后期再买 |\n\n'
         '顺序很重要：**先用万用表排除供电和连线，再用逻辑分析仪看协议，最后才动示波器。**'
         '八成的「不工作」在前两步就能定位，真正需要看边沿质量和模拟量的场合是少数。\n\n'
         '> [!TIP] 逻辑分析仪是性价比最高的那件\n'
         '> 它能把 I2C、SPI、UART 直接解析成字节显示。初学阶段最常见的「发出去了但对方没反应」，'
         '接上去看一眼就知道是没发、发错了、还是对方没应答——这件事万用表做不到，而便宜的型号就够用。\n\n'
         '> [!NOTE] 别在选型上卡住\n> 51 选 STC89C52，STM32 选 F103C8T6（蓝板）或 F401 系列就够学完本笔记。'),
        ('## 四、怎么判断一个阶段真的学完了',
         '不要用「看完了几章」衡量，用**能不能独立跑出一个结果**衡量。每个阶段给自己一道验收题：\n\n'
         '| 阶段 | 验收题 | 卡住说明还缺什么 |\n| --- | --- | --- |\n'
         '| ① 打底 | 拿到一块没接过的 51 板，自己接线点亮 LED、读出按键 | 原理图看不懂，或准双向 IO 没理解 |\n'
         '| ② 51 外设 | 用定时器做 1 ms tick，串口每秒打印一次计数，主循环不许用 delay | 还在用阻塞延时，没建立非阻塞思维 |\n'
         '| ③ STM32 | 用 DMA 搬 ADC 数据，串口打印平均值，CPU 占用接近 0 | 时钟树没配通，或不理解 DMA 和中断的分工 |\n'
         '| ④ 工程化 | 做一个能 OTA 升级、能看日志、能定位 HardFault 的固件 | 缺的是工具链和工程习惯，不是芯片知识 |\n\n'
         '验收题的共同点是**都有一个看得见的结果**，而且都要求「自己从零接线和配置」。'
         '照着教程改参数能跑通，不等于学会了；换一块板子还能跑通，才算。'),
    ],
    fig(
        [(25, 60, 150, 46, '① 51 打底', '时序 / 寄存器 / 中断', 'b1'),
         (210, 60, 150, 46, '② 51 外设', '串口 / 总线 / 显示', 'b2'),
         (395, 60, 150, 46, '③ STM32', '时钟树 / DMA / HAL', 'b3'),
         (580, 60, 155, 46, '④ 工程化', 'RTOS / 调试 / 发布', 'b5')],
        [(175, 83, 210, 83, 'l'), (360, 83, 395, 83, 'l'), (545, 83, 580, 83, 'l')],
        '图 1：四个阶段，每阶段都要能独立跑通一个小项目再往前走',
        head='概念在 51 上建立，在 STM32 上扩展',
        foot='51 学「为什么」 · STM32 学「怎么做大」 · 工具链贯穿全程'),
    ('路线不是越多越好',
     ['先把 LED、按键、定时器、串口四件事在 51 上做熟，再换 STM32。',
      '每换一个外设，都先画出它的时序或数据流，再写代码。',
      '保留一个能跑通的最小工程作为基线，配置改动一次只改一处。'],
     ('最小工程是基线', '能把最小系统稳定跑起来的工程，是你排查所有新问题的对照物。')),
    ['没看晶振与复位电路就怀疑程序写错', '在 STM32 上直接改 HAL 库源码而不记录版本',
     '把所有外设都学完才动手做项目', '不保存能跑通的基线工程'],
    [('为什么说先学 51 再学 STM32 更稳？',
      '51 结构简单，寄存器与硬件行为一一对应，能把时序、中断、寄存器这些概念看透；STM32 的 HAL 封装了更多细节，概念不清时难以定位问题。'),
     ('学习路线里四个阶段的核心分别是什么？',
      '打底（C 与硬件、最小系统）、51 外设（定时器/串口/总线）、STM32（时钟树/NVIC/DMA/ADC）、工程化（RTOS/调试/构建/Bootloader）。'),
     ('为什么第一天就要用 Git？',
      '固件问题常由配置改动引起，Git 能 diff 和回退；备份只能告诉你「以前能跑」，不能告诉你改了什么。'),
     ('工具链里哪些是必备的？',
      '编译器与烧录工具、万用表、逻辑分析仪；示波器在模拟信号和边沿问题上有不可替代的作用。')],
)

write(
    'start/c-hardware', '基础', ['C语言', 'volatile', '位运算', '内存', '硬件基础'],
    '嵌入式 C 语言的关键不是语法，而是位运算、volatile、指针与内存布局如何映射到真实硬件。',
    'C 语言与硬件基础',
    ['单片机程序本质是对**寄存器地址**读写，C 的位运算和指针正好表达这件事。',
     '`volatile` 用来告诉编译器「这个地址的值会被硬件改变」，不能优化掉重复读取。',
     '栈、堆、全局区在单片机上空间有限；不理解布局，迟早遇到莫名复位。'],
    [
        ('## 一、寄存器就是内存地址',
         '外设寄存器被映射到统一的地址空间。往某个地址写 1，就是把引脚拉高；读某个地址，就是读取引脚电平。\n\n'
         '```c\n#define P1  (*(volatile unsigned char *)0x90)\nP1 = 0x01;        // 最低位输出高电平\nP1 |= 0x02;       // 置位第 1 位，不影响其他位\nP1 &= ~0x04;      // 清位第 2 位\n```\n\n'
         '这三行分别是**赋值、置位、清位**。后面的驱动代码几乎都是它们的组合。'),
        ('## 二、位运算的四个常用动作',
         '| 动作 | 写法 | 说明 |\n| --- | --- | --- |\n'
         '| 置位 | `x |= (1<<n)` | 只把第 n 位设为 1 |\n'
         '| 清位 | `x &= ~(1<<n)` | 只把第 n 位设为 0 |\n'
         '| 翻转 | `x ^= (1<<n)` | 第 n 位取反 |\n'
         '| 判位 | `if (x & (1<<n))` | 检查第 n 位 |\n\n'
         '> [!TIP] 用宏给位起名字\n> `#define LED_PIN (1<<0)` 比裸写 `0x01` 可读得多，改引脚时只改一处。\n\n'
         + FIG_BITOPS + '\n\n'
         '四个动作里，最容易出事的是**用 `=` 代替 `|=`**：\n\n'
         '```c\n'
         'P1 = 0x08;        // 错：b3 置 1 的同时，另外七位全被清成 0\n'
         'P1 |= 0x08;       // 对：只动 b3\n'
         '```\n\n'
         '在只接了一个 LED 的练习板上，这两行看起来效果一样，所以坑会一直埋着。'
         '等到同一个端口上还挂着继电器或片选信号时，一句 `P1 = 0x08` 就会把它们一起关掉，'
         '而现象往往是「改了 LED 的代码，结果屏幕黑了」。\n\n'
         '> [!WARNING] 读—改—写不是原子的\n'
         '> `P1 |= 0x08` 展开后是「读 P1 → 或上 0x08 → 写回 P1」三步。'
         '如果中断在中间修改了 P1 的其他位，写回时会把中断的修改覆盖掉。'
         '多处代码共用一个端口时，要么关中断保护，要么用芯片提供的位寻址（51 的 `P1_3 = 1`）。'),
        ('## 三、volatile 什么时候必须加',
         '- 被硬件改变的状态寄存器（如串口接收标志）；\n'
         '- 在中断里修改、主循环里读取的变量；\n'
         '- 内存映射外设寄存器。\n\n'
         '不加 `volatile` 时，编译器可能把「重复读同一个地址」优化成一次读。看这段等标志的代码：\n\n'
         '```c\n'
         'uint8_t flag;                 // 漏了 volatile\n'
         'void main(void) {\n'
         '    while (flag == 0) { }     // 等中断把 flag 置 1\n'
         '    do_work();\n'
         '}\n'
         '```\n\n'
         '编译器看到循环体里没人改 `flag`，就把它读一次装进寄存器，循环里只比较寄存器——'
         '于是中断改了内存里的 `flag` 也没用，**程序永远卡在这个 while**。\n\n'
         '这个坑有两个讨厌之处：一是 `-O0` 下常常「正常」，开了优化才出问题，'
         '于是容易误判成「编译器 bug」；二是加上 `volatile` 后现象立刻消失，但如果不理解原因，'
         '下次换个地方还会再犯。\n\n'
         '反过来也别滥用。`volatile` 会禁止编译器把变量放进寄存器，循环里每次都要访存。'
         '一个只在主循环里用的计数器加上 `volatile`，白白慢几倍。判断标准只有一条：'
         '**这个变量会不会在「当前这段代码」之外被改变**——会，就加；不会，就别加。'),
        ('## 四、内存布局初识',
         '- **全局区 / 静态区**：编译时确定，放全局变量与 `static`。\n'
         '- **栈**：局部变量、函数调用现场。中断嵌套和多任务都会吃栈。\n'
         '- **堆**：`malloc` 的区域。小内存 MCU 上尽量少用，碎片化后很难回收。\n\n'
         'STM32 的启动文件里定义了栈和堆大小，栈溢出通常表现为随机的硬故障或复位，见 [内存、栈与堆优化](#/advanced/memory)。\n\n'
         '**栈到底要多大？** 粗略估法：把调用最深的那条路径上每个函数的局部变量加起来，'
         '再加上中断现场（Cortex-M 自动压 8 个字 = 32 字节，加上 ISR 自己的局部变量），'
         '最后乘 1.5 留余量。举个数：主路径占 400 字节，最深的 ISR 占 200 字节，'
         '允许一层嵌套，那就是 (400 + 200×2) × 1.5 = 1200 字节，栈配 1.5 KB 比较稳妥。\n\n'
         '**栈溢出长什么样？** 它不会报错，而是悄悄把栈底下方的全局变量改掉。典型现象是：'
         '某个和当前代码毫无关系的全局变量莫名其妙变了值，或者函数返回后跑飞（返回地址被覆盖）。'
         '一旦出现「只有在调用某个深层函数之后才出问题」，就该怀疑栈。\n\n'
         '> [!TIP] 用填充法量实际栈深度\n'
         '> 启动时把整个栈区填成固定值（比如 `0xAA`），跑一段时间后看还有多少没被覆盖，'
         '> 就知道实际用掉了多少。这比估算准得多，很多 RTOS 自带这个功能。'),
    ],
    fig(
        [(30, 65, 150, 50, 'Flash', '代码 / 常量', 'b1'),
         (215, 65, 150, 50, '全局区', '全局 / static', 'b2'),
         (400, 65, 150, 50, '栈', '局部变量 / 调用', 'b3'),
         (585, 65, 145, 50, '堆', 'malloc', 'b5')],
        [(180, 90, 215, 90, 'l'), (365, 90, 400, 90, 'l'), (550, 90, 585, 90, 'l')],
        '图 1：固件里的四类内存，栈和堆最容易在小 MCU 上出问题',
        head='寄存器是地址，变量是内存，代码也是内存',
        foot='栈溢出 ≈ 随机复位 · 堆碎片 ≈ 用着用着就分配失败'),
    ('位操作是对的，类型宽度不一定是',
     ['51 的 `int` 常是 16 位，STM32 上是 32 位；跨芯片移植时不要假设宽度。',
      '用 `<stdint.h>` 里的 `uint8_t` / `uint32_t` 明确宽度，寄存器操作尤其如此。',
      '中断里修改的变量要加 `volatile`，多字节变量还要考虑原子性。'],
     ('跨芯片先定类型宽度', '同样一句 `int x = 65535;`，在两种芯片上结果可能完全不同。')),
    ['用 `=` 改寄存器把其他位一起清掉', '该加 volatile 的标志位没加', '在大栈上开大数组',
     '在整个项目里随意使用 malloc', '假设 int 在所有 MCU 上都是 32 位'],
    [('寄存器置位和清位应该怎么写？',
      '置位用 `x |= (1<<n)`，清位用 `x &= ~(1<<n)`，翻转用 `x ^= (1<<n)`；避免直接赋值影响其他位。'),
     ('volatile 的作用是什么？',
      '告诉编译器该变量可能被硬件或中断改变，不能优化掉重复读取；常用于状态寄存器和中断共享标志。'),
     ('51 与 STM32 上 C 语言最容易踩的类型坑是什么？',
      'int 宽度不同（常见 16 位与 32 位）；跨芯片代码应使用 stdint.h 的固定宽度类型。'),
     ('为什么小内存 MCU 上要少用 malloc？',
      '堆空间有限且容易产生碎片，分配失败难以预测；能用静态缓冲区就别动态分配。')],
)

write(
    'c51/min-system', '基础', ['51', '最小系统', '晶振', '复位', '时序'],
    '51 最小系统的三件套：电源、晶振、复位。讲清机器周期与指令周期，以及为什么「能烧进去」不等于「能跑起来」。',
    '51 最小系统与时序',
    ['最小系统 = 电源 + 晶振 + 复位 + 芯片；少任何一项都可能表现为「程序没运行」。',
     '51 的一个机器周期等于 12 个时钟周期（经典 12T 内核），延时与定时器都据此计算。',
     'EA 引脚决定从内部还是外部取程序，接错会导致程序死活跑不起来。'],
    [
        ('## 一、先画最小系统',
         '经典 8051 最小系统只需要：\n\n'
         '- **电源**：VCC 接 5V（或对应电平），GND 接地，VCC 与 GND 之间放 0.1uF 去耦电容。\n'
         '- **晶振**：晶振接 XTAL1 / XTAL2，两个 20pF 左右电容接地；也可用有源晶振直接输入时钟。\n'
         '- **复位**：RST 引脚接电容到 VCC、电阻到 GND，上电瞬间产生高电平复位。\n'
         '- **EA**：使用内部程序存储器时接高电平；接低电平会从外部存储器取指。\n\n'
         '> [!WARNING] 先量电源再写代码\n> 超过一半的「程序不跑」是电源、复位或晶振问题。上电后先量 VCC，再看 RST 是否回到低电平。\n\n'
         + FIG_POWERUP + '\n\n'
         '这四件套不是并列关系，而是**有先后的**：电源先稳住，晶振才能起振；晶振稳定振荡之后，'
         '复位才能释放；复位一释放，PC 归零，程序从 `0000H` 开始跑。任何一步提前，后面都站不住。\n\n'
         '最常见的就是**复位释放得太早**。晶振从上电到稳定振荡需要几毫秒到几十毫秒（石英晶体要'
         '「起振」，不是通电就有波形），如果 RC 时间常数太小，复位在晶振还没稳的时候就撤了，'
         'CPU 拿着不稳定的时钟去取第一条指令，结果就是**有时能跑、有时不能**——而且室温、电源'
         '上电速度稍微一变，表现还会跟着变。\n\n'
         '取值上留足余量：10 µF 配 10 kΩ，时间常数 τ = 100 ms，远大于晶振起振所需，上电成功率最稳。'
         '很多开发板用 10 µF + 10 kΩ 就是这个道理。'),
        ('## 二、时钟与时序',
         '经典 51 内核把晶振频率 12 分频作为机器周期。12 MHz 晶振下：\n\n'
         '- 时钟周期 = 1/12 MHz ≈ 83.3 ns；\n'
         '- 机器周期 = 12 × 83.3 ns = 1 us；\n'
         '- 多数指令需要 1～2 个机器周期。\n\n'
         '所以老代码里 `for(i=0;i&lt;110;i++);` 常用来粗略延时 1 ms。但这个数字是**试出来的，不是算出来的**：\n\n'
         '```text\n'
         '12 MHz 12T 内核：1 个机器周期 = 1 µs\n'
         '空循环一轮大约 8~9 个机器周期（取决于编译器怎么生成）\n'
         '110 轮 ≈ 900~1000 µs ≈ 1 ms\n'
         '```\n\n'
         '它有三个致命依赖：**编译器**（Keil 和 SDCC 生成的循环指令数不同）、'
         '**优化等级**（开了优化可能整个循环被删掉）、**晶振频率**（换成 11.0592 MHz 就差 8%）。'
         '所以它只配用来「上电闪一下灯」这种不在乎精度的场合。\n\n'
         '> [!CAUTION] 空循环可能被优化掉\n'
         '> `for(i=0;i&lt;110;i++);` 里 `i` 没有任何副作用，编译器完全有权把整个循环删掉。'
         '> 把 `i` 声明成 `volatile` 能阻止这件事，但更好的做法是从一开始就用定时器。\n\n'
         '需要准确时序时只有一条路：**用定时器**。它由硬件计数，和编译器、优化等级都无关，'
         '见 [定时器与中断](#/c51/timer-irq)。'),
        ('## 三、复位后发生了什么',
         '复位把 PC 清零、IO 口恢复为高电平、部分寄存器回到默认值。程序从 `0000H` 开始执行。\n\n'
         '如果复位电路时间常数太小，晶振还没起振就结束复位，程序会从不确定状态开始——表现是「有时能跑，有时不能」。\n\n'
         '复位后的默认状态有几条值得记住，因为它们会影响你开机第一秒看到的现象：\n\n'
         '| 项目 | 复位后的值 | 实际影响 |\n| --- | --- | --- |\n'
         '| PC | 0000H | 从程序最开头执行 |\n'
         '| P0~P3 | 全为 0xFF（高电平） | 接了低电平点亮的 LED 会**全灭**，这是正常的 |\n'
         '| SP | 07H | 栈从 08H 往上长，和工作寄存器区挨着 |\n'
         '| 中断使能 | 全关 | 不手动开 EA，任何中断都不会进 |\n'
         '| 定时器 | 停止 | TR0/TR1 要自己置 1 |\n\n'
         '> [!TIP] 用 LED 判断复位是否正常\n'
         '> 把一只 LED 接成低电平点亮。上电瞬间它应该是灭的（P1 复位为 0xFF），'
         '> 然后才被你的初始化代码点亮。如果上电就常亮不灭，说明**程序根本没跑起来**，'
         '> 引脚还停在复位状态——这一眼就能把「程序逻辑错」和「根本没启动」区分开。'),
        ('## 四、烧录不成功先查什么',
         '- 串口下载：检查 TX/RX 是否交叉接、共地、电平匹配（51 多为 5V TTL，不能直连 RS232）。\n'
         '- 并口/专用编程器：检查芯片型号与供电。\n'
         '- STC 系列冷启动下载：先点下载再上电，是它的正常流程，不是故障。'),
    ],
    fig(
        [(30, 70, 150, 48, '电源 5V', '去耦 0.1uF', 'b1'),
         (215, 70, 150, 48, '晶振', 'XTAL1 / XTAL2', 'b2'),
         (400, 70, 150, 48, '复位电路', 'RST 上电复位', 'b3'),
         (585, 70, 145, 48, '8051', 'EA 接高电平', 'b5')],
        [(180, 94, 215, 94, 'l'), (365, 94, 400, 94, 'l'), (550, 94, 585, 94, 'l')],
        '图 1：51 最小系统四件套，先确认电源和复位再怀疑程序',
        head='能烧进去 ≠ 能跑起来',
        foot='12 MHz 晶振 → 机器周期 1 us（经典 12T 内核）'),
    ('12T 与 1T 不是一回事',
     ['传统 8051 是 12T，一个机器周期 12 个时钟；STC 一些新型号是 1T，速度差一个数量级。',
      '延时循环和软件时序必须按具体芯片的时钟结构重算。',
      '定时器初值也要按对应内核计算，不能照搬旧例程。'],
     ('先确认内核类型', '同样 12 MHz，12T 与 1T 的定时器溢出时间差 12 倍。')),
    ['没接 EA 或 EA 接错电平', '电源没加去耦电容', '复位时间太短', 'TX/RX 接反或没共地',
     '把软件延时当精确时钟用'],
    [('51 最小系统包含哪些部分？',
      '电源与去耦、晶振与负载电容、复位电路、芯片与 EA 配置；缺一项都可能表现为程序不运行。'),
     ('12 MHz 经典 12T 51 的机器周期是多少？',
      '12 个时钟周期，即 1 us；定时器初值和软件延时都基于这个基准。'),
     ('为什么程序「有时能跑有时不能」要怀疑复位电路？',
      '复位时间太短时晶振尚未稳定，程序从不确定状态开始；上电表现随机。'),
     ('串口下载失败最先查什么？',
      'TX/RX 是否交叉、是否共地、电平是否匹配；STC 冷启动下载还需先点下载再上电。')],
)

write(
    'c51/gpio', '基础', ['51', 'GPIO', 'LED', '按键', '消抖'],
    '从点亮 LED 到读取按键：理解 51 的准双向 IO、灌电流能力，以及为什么按键必须消抖。',
    'GPIO：LED 与按键',
    ['51 的 P0 口是开漏结构，需要上拉电阻；P1/P2/P3 内部有上拉。',
     '灌电流能力通常强于拉电流，LED 常接成「IO 低电平点亮」。',
     '机械按键在闭合/断开时会抖动 5～20 ms，必须做硬件或软件消抖。'],
    [
        ('## 一、点亮 LED',
         '典型接法：LED 阳极经限流电阻接 VCC，阴极接 IO。输出低电平时 LED 亮。\n\n'
         '```c\n#include <reg52.h>\nsbit LED = P1^0;\nvoid main(void) {\n    while (1) { LED = 0; }\n}\n```\n\n'
         '限流电阻按 `(VCC - Vf) / If` 估算。把数字代进去算一遍：\n\n'
         '```text\n'
         'VCC = 5 V，红色 LED 正向压降 Vf ≈ 2 V，希望电流 If = 5 mA\n'
         'R = (5 - 2) / 0.005 = 600 Ω\n'
         '实际取 510 Ω → If ≈ 5.9 mA；取 1 kΩ → If ≈ 3 mA\n'
         '```\n\n'
         '两个值都能点亮，差别只是亮度。**不要为了亮而取到 100 Ω**：那时电流 30 mA，'
         '已经超过单个 IO 的持续能力，轻则 IO 口电压被拉高导致逻辑电平不对，重则烧端口。\n\n'
         '不同颜色的 Vf 差别不小，算的时候别套用红色的 2 V：\n\n'
         '| 颜色 | 典型 Vf | 5V 下取 1 kΩ 的电流 |\n| --- | --- | --- |\n'
         '| 红 / 黄 | 1.8 ~ 2.2 V | 约 3 mA |\n'
         '| 绿 | 2.0 ~ 2.4 V | 约 2.7 mA |\n'
         '| 蓝 / 白 | 2.8 ~ 3.4 V | 约 1.8 mA |\n\n'
         '所以同一块板子上红绿蓝用同样的电阻，看起来亮度会明显不一样——这不是 LED 坏了。'),
        ('## 二、准双向 IO 的特点',
         '51 的 IO 读作输入前要先写 1，让它进入高阻输入状态。这是初学者常踩的坑：\n\n'
         '```c\nP1 = 0xFF;      // 先把 P1 全部置 1\nif (P1_0 == 0) { /* 按键按下 */ }\n```\n\n'
         'P0 口没有内部上拉，做输入时必须外接上拉电阻，否则引脚悬空，读数随机。\n\n'
         + FIG_QUASI_IO + '\n\n'
         '「读之前先写 1」这条规矩，从结构图上一看就明白：锁存器里是 0 时，**强下拉管一直导通**，'
         '引脚被死死按在低电平上，外面无论接什么你读到的都是 0。只有写 1 让下拉管截止，'
         '引脚才由弱上拉抬到高电平，这时外部拉低才能被读出来。\n\n'
         '同一张图也解释了另外两件事：\n\n'
         '- **为什么灌电流远大于拉电流。** 下拉是一只导通阻抗很低的管子，能吸十几 mA；'
         '上拉只是个几十 kΩ 的弱电阻，输出高电平时只能提供几十 µA。所以 LED 接成'
         '「阳极接 VCC、阴极接 IO、写 0 点亮」才有足够电流。\n'
         '- **为什么 P0 做输出也常要外接上拉。** P0 连弱上拉都没有（它要兼做地址总线），'
         '写 1 时引脚是高阻态而不是高电平，不接上拉就没法输出有效的高。\n\n'
         '> [!CAUTION] 不要把两个 IO 直接对接\n'
         '> 一个写 0、一个写 1 时，强下拉管直接对着弱上拉，虽然电流被上拉电阻限制住不至于烧，'
         '> 但电平是乱的。两块板子之间通信要共地，并且约定好谁是输出谁是输入。'),
        ('## 三、按键消抖',
         '机械触点抖动会产生多次高低变化。软件消抖最简单可靠：\n\n'
         '- 检测到电平变化后延时 10～20 ms；\n'
         '- 再读一次，仍为按下才确认；\n'
         '- 松开时同理，避免一次按下触发多次动作。\n\n'
         '> [!TIP] 别用长延时“等”\n> `delay_ms(20)` 在简单项目里够用，但会阻塞其他任务。多任务场景应改成定时扫描，见 [裸机架构与状态机](#/rtos/baremetal)。\n\n'
         '**非阻塞的写法**是在定时器中断里每 10 ms 采一次样，主循环只看结果：\n\n'
         '```c\n'
         'volatile uint8_t key_state;      // 已消抖的稳定状态\n'
         'void timer0_isr(void) interrupt 1 {\n'
         '    static uint8_t last, cnt;\n'
         '    uint8_t now = KEY_PIN;       // 每 10 ms 进来一次\n'
         '    if (now != last) { last = now; cnt = 0; }\n'
         '    else if (cnt < 2) {          // 连续 2 次相同才认\n'
         '        if (++cnt == 2) key_state = now;\n'
         '    }\n'
         '}\n'
         '```\n\n'
         '「连续 2 次相同」意味着抖动要持续超过 20 ms 才会被误认，而机械抖动一般在 5~20 ms，'
         '所以这个阈值够用。想更稳就把次数加到 3，代价是按键响应慢 10 ms——'
         '**消抖本质上就是在「响应快」和「不误触发」之间选一个延迟**。\n\n'
         '硬件消抖是另一条路：按键并联一个 0.1 µF 电容，配合 10 kΩ 上拉，时间常数 '
         'τ = 10k × 0.1µ = 1 ms，再串一级施密特触发器整形。它不占 CPU，但每个按键都要加元件，'
         '按键多了成本和板面都划不来。所以**少量关键按键用硬件，矩阵键盘一律用软件**。'),
        ('## 四、矩阵键盘怎么扫',
         '4×4 键盘用 4 行输出、4 列输入。逐行拉低，读列线，哪列为低就定位到交叉点。\n\n'
         '扫描频率 100 Hz 左右就够；太快会浪费 CPU，太慢手感迟钝。扫描时同样要消抖。\n\n'
         '矩阵键盘有一个纯软件解决不了的问题叫**鬼键（ghosting）**。当同时按下三个键、'
         '而它们恰好构成一个矩形的三个角时，电流会绕着走：第 1 行拉低 → 经按键 A 到第 1 列 → '
         '经按键 B 回到第 2 行 → 经按键 C 到第 2 列，于是你会读到第四个角上「有键按下」，'
         '但那里根本没人按。\n\n'
         '| 方案 | 做法 | 代价 |\n| --- | --- | --- |\n'
         '| 忽略 | 只支持单键，检测到多键就全部丢弃 | 最简单，够用于大多数场合 |\n'
         '| 二极管隔离 | 每个按键串一只二极管挡住回流 | 每键多一个元件，支持全键无冲 |\n'
         '| 限制组合 | 把需要同时按的键排在同一行 | 布局受限 |\n\n'
         '普通设备选第一种就行；只有键盘、游戏手柄这类需要多键同按的才上二极管。\n\n'
         '> [!TIP] 扫描时列线要有确定电平\n'
         '> 行输出用 51 的准双向口时，非选中行要写 1（高阻），否则多行同时为 0，整个矩阵都是糊的。'
         '> 列输入则必须有上拉，没按键时读到 1——P0 做列线时别忘了外接上拉。'),
    ],
    fig(
        [(30, 60, 160, 50, '按键按下', '电平抖动 5~20ms', 'b1'),
         (225, 60, 150, 50, '延时 15ms', '第一次确认', 'b2'),
         (410, 60, 150, 50, '再次读取', '状态仍为按下', 'b3'),
         (595, 60, 135, 50, '确认动作', '只触发一次', 'b5')],
        [(190, 85, 225, 85, 'l'), (375, 85, 410, 85, 'l'), (560, 85, 595, 85, 'l')],
        '图 1：软件消抖的两段确认流程，核心是「变化后等一会儿再读」',
        head='按键不是数字信号，是有抖动的机械触点',
        foot='输入前先写 1 · P0 需外接上拉 · 按下与松开都要消抖'),
    ('拉电流与灌电流',
     ['51 的低电平灌电流能力通常强于高电平拉电流，LED 优先接成低电平点亮。',
      '单个 IO 电流有限，驱动继电器、蜂鸣器必须加三极管或驱动芯片。',
      '长线连接时串一个小电阻并加施密特触发，边沿才可靠。'],
     ('LED 亮度不对先看接法', '同样是限流电阻，高电平驱动与低电平驱动的实际电流可能差很多。')),
    ['P0 口当输入不加上拉电阻', '读 IO 前没先写 1', '按键不消抖导致一次按下触发多次',
     '用 IO 直接驱动继电器', '限流电阻过小导致 IO 过载'],
    [('51 的 P0 口做输入为什么要外接上拉？',
      'P0 是开漏结构，没有内部上拉；悬空时电平不确定，必须外接上拉电阻。'),
     ('准双向 IO 读输入前要做什么？',
      '先向该口写 1，使输出管截止、引脚进入输入状态，然后再读。'),
     ('按键为什么要消抖？',
      '机械触点闭合与断开会抖动 5～20 ms，不处理会被识别成多次按下；可延时后二次确认。'),
     ('为什么 LED 常接成低电平点亮？',
      '51 的灌电流能力通常强于拉电流，低电平点亮能获得更可靠的亮度。')],
)

write(
    'c51/timer-irq', '基础', ['51', '定时器', '中断', '溢出', '波特率'],
    '51 定时器与中断：从预装初值到中断服务程序，讲清「为什么延时不能靠循环」以及中断里该做什么、不该做什么。',
    '定时器与中断',
    ['定时器的本质是计数器：每个机器周期加 1，溢出时置标志或触发中断。',
     '16 位定时器初值 = 65536 - 需要的计数次数；晶振与内核分频决定每次计数的时间。',
     '中断服务程序要短：置标志、读数据就退出，复杂处理放主循环。'],
    [
        ('## 一、定时器的两个模式',
         '以模式 1（16 位定时）为例，12 MHz 经典 12T 内核每 1 us 加 1。要定时 1 ms，需要 1000 次计数：\n\n'
         '```c\nTH0 = (65536 - 1000) / 256;\nTL0 = (65536 - 1000) % 256;\nTR0 = 1;   // 启动定时器 0\n```\n\n'
         '查询方式下轮询 `TF0`；中断方式下使能 `ET0` 与 `EA`，溢出后自动跳到中断向量。\n\n'
         + FIG_IRQ_TIMING + '\n\n'
         '初值怎么算，把过程写全一遍就不会忘：\n\n'
         '```text\n'
         '目标：12 MHz 晶振、12T 内核，定时 1 ms\n'
         '每个机器周期 = 12 / 12 MHz = 1 µs\n'
         '1 ms 需要计数 1000 次\n'
         '16 位定时器从初值加到 65536 溢出，所以初值 = 65536 − 1000 = 64536\n'
         'TH0 = 64536 / 256 = 252 (0xFC)，TL0 = 64536 % 256 = 24 (0x18)\n'
         '```\n\n'
         '换晶振就要重算。11.0592 MHz 下机器周期是 1.085 µs，1 ms 只能计 921 次，'
         '初值变成 65536 − 921 = 64615——**这也是为什么别人的代码抄过来定时就不准**。\n\n'
         '图上还有两件容易忽略的事。一是 **TF0 由硬件置位，但进中断后由硬件自动清零**，'
         '不用你管（这和串口的 RI/TI 不同，那两个必须软件清）。二是**从溢出到真正进 ISR 有延迟**：'
         'CPU 要先把当前指令执行完，再压栈跳转，这中间有 1~8 个机器周期的抖动。'
         '做微秒级时序时这个抖动不能忽略，做毫秒级 tick 则完全无所谓。'),
        ('## 二、中断系统',
         '51 有 5 个基本中断源：外部中断 0/1、定时器 0/1、串口。中断向量固定在程序存储器的特定地址。\n\n'
         '```c\nvoid timer0_isr(void) interrupt 1 {\n    TH0 = (65536 - 1000) / 256;\n    TL0 = (65536 - 1000) % 256;\n    tick_ms++;\n}\n```\n\n'
         '> [!WARNING] 中断里重新装初值\n> 模式 1 不会自动重装，漏装会导致第二次开始定时时长完全错误。模式 2（8 位自动重装）常用于波特率发生器。\n\n'
         '漏装初值的现象很有特点：**第一次定时是准的，之后变成固定的 65.536 ms**'
         '（16 位从 0 数满）。所以「刚上电那一下正常，然后节奏就慢下来」基本就是这个原因。\n\n'
         '两种模式的分工也值得记一下：\n\n'
         '| 模式 | 位宽 | 重装 | 典型用途 |\n| --- | --- | --- | --- |\n'
         '| 模式 1 | 16 位 | 要软件重装 | 毫秒级 tick、长定时 |\n'
         '| 模式 2 | 8 位 | 硬件自动重装 | 波特率发生器、固定短周期 |\n\n'
         '波特率发生器必须用模式 2，原因就是**它不能有抖动**：串口每一位的宽度都靠它，'
         '要是每次都等中断去重装，那点延迟累积起来就会让后面几位采错。'),
        ('## 三、中断里能做什么',
         '判断标准只有一个：**这段代码会不会让 ISR 跑得比中断间隔还久**。'
         '1 ms 的 tick 中断，ISR 就不能占到 1 ms——否则下一次中断来的时候上一次还没结束，'
         '轻则丢中断，重则栈越压越深直接跑飞。\n\n'
         '| 适合 | 不适合 |\n| --- | --- |\n'
         '| 置事件标志、累加计数器 | 长延时、复杂计算 |\n'
         '| 读取并清空外设标志 | 调用不可重入函数 |\n'
         '| 搬移少量固定长度数据 | 打印大量日志、动态内存分配 |\n\n'
         '共享变量要加 `volatile`；多字节变量在 8 位机上被中断打断时可能读到「半新半旧」的值，需要关中断保护。'),
        ('## 四、定时器还能做串口波特率',
         '定时器 1 的模式 2 常作为串口波特率发生器。波特率与晶振、SMOD 位、初值相关：\n\n'
         '`波特率 = 晶振 / (12 或 6) / (256 - 初值) / 32`（具体公式按芯片手册核对）。\n\n'
         '这也解释了为什么串口通信对晶振精度敏感：波特率误差累积后，两边采样点会错开。'),
    ],
    fig(
        [(30, 65, 160, 50, '计数器加 1', '每个机器周期', 'b1'),
         (225, 65, 150, 50, '溢出', 'TFx 置位', 'b2'),
         (410, 65, 150, 50, '中断向量', '跳转 ISR', 'b3'),
         (595, 65, 135, 50, '清标志 / 重装', '退出中断', 'b5')],
        [(190, 90, 225, 90, 'l'), (375, 90, 410, 90, 'l'), (560, 90, 595, 90, 'l')],
        '图 1：定时器从计数到中断的完整链路，漏掉任一步都会「中断不进来」',
        head='定时器是硬件计数器，中断是它的通知方式',
        foot='初值 = 65536 - 计数次数 · 模式 1 必须手动重装'),
    ('中断与主循环的分工',
     ['中断负责「发生了什么」，主循环负责「怎么处理」；这样时序确定、逻辑清晰。',
      '标志位用 volatile；主循环读取后清标志，避免在中断里做长任务。',
      '中断嵌套要谨慎：资源竞争与栈开销都会上升。'],
     ('短中断是纪律', '中断服务程序越长，系统最坏响应时间越难估计。')),
    ['模式 1 溢出后忘记重装初值', '中断服务程序里做长延时', '共享变量没加 volatile',
     '多字节变量在中断与主循环间无保护', '波特率初值按错误的晶振频率计算'],
    [('12 MHz 经典 12T 的 51，定时 1 ms 需要多少次计数？',
      '1000 次；机器周期为 1 us，初值为 65536 - 1000。'),
     ('模式 1 中断里为什么要重装 TH/TL？',
      '模式 1 不会自动重装，溢出后计数器归零；不重装则下一次定时时长错误。'),
     ('中断服务程序适合做什么？',
      '置标志、累加计数、读取并清空外设标志、搬移少量数据；复杂计算和长延时应放到主循环。'),
     ('为什么串口波特率对晶振敏感？',
      '波特率由定时器初值和晶振频率算出；晶振误差会让采样点逐渐偏离，导致接收错误。')],
)

write(
    'c51/uart', '基础', ['51', 'UART', '波特率', 'RI', 'TI'],
    '51 串口通信：波特率发生器、发送与接收标志、为什么 RI/TI 必须软件清零，以及如何写一个不丢字节的接收缓冲。',
    '串口通信',
    ['UART 是异步通信：双方事先约好波特率、数据位、校验位和停止位。',
     '51 的 RI/TI 标志必须由软件清零；中断入口不会自动帮你清。',
     '接收要用缓冲区与头尾指针，避免在中断里处理整帧数据。'],
    [
        ('## 一、初始化四件事',
         '1. 定时器 1 设为模式 2，装入波特率初值并启动；\n'
         '2. `SCON` 设为模式 1（8 位 UART），允许接收 `REN = 1`；\n'
         '3. 需要中断时使能 `ES` 与 `EA`；\n'
         '4. 双方参数一致：波特率、8N1（8 数据位、无校验、1 停止位）。\n\n'
         '> [!CAUTION] 电平匹配\n> 51 多是 5V TTL 串口，PC 的 RS232 电平是 ±12V，必须经过 MAX232 之类的转换；与 3.3V MCU 通信也要确认引脚是否容忍 5V。\n\n'
         + FIG_UART_FRAME + '\n\n'
         '「异步」的意思是**没有时钟线**，双方各用各的时钟。接收方靠起始位的下降沿对齐，'
         '然后按约定的波特率，在每一位的**正中间**采样。这就引出一个关键约束：\n\n'
         '采到第 9 位（停止位）时，累计误差已经走过了 9.5 个位时间。要保证这一点还落在正确的位里，'
         '误差必须小于 0.5 / 9.5 ≈ **5%**。实际还要留余量，所以工程上要求波特率误差控制在 2% 以内。\n\n'
         '这解释了 51 开发板为什么普遍用 **11.0592 MHz** 这个看起来很奇怪的晶振：\n\n'
         '```text\n'
         '11.0592 MHz：11059200 / 12 / 32 / 9600 = 3.0  → 初值 0xFD，误差 0%\n'
         '12 MHz     ：12000000 / 12 / 32 / 9600 = 3.26 → 只能取 3，误差约 8.5%\n'
         '```\n\n'
         '8.5% 已经超过 5% 的上限，所以 12 MHz 晶振配 9600 波特率**必然乱码**。'
         '这不是代码写错了，是晶振选错了——很多人第一次调串口卡在这里。'),
        ('## 二、发送与接收',
         '```c\nvoid uart_putc(unsigned char c) {\n    SBUF = c;\n    while (!TI);   // 等发送完成\n    TI = 0;        // 软件清零\n}\n\nvoid uart_isr(void) interrupt 4 {\n    if (RI) {\n        RI = 0;\n        rx_buf[rx_head++] = SBUF;   // 只搬一个字节\n    }\n    if (TI) TI = 0;\n}\n```\n\n'
         '接收中断里只做「取一个字节放进缓冲」，帧解析放到主循环。\n\n'
         '> [!WARNING] RI 和 TI 共用一个中断入口\n'
         '> 51 的串口收和发是同一个中断号（4）。进中断后必须**分别判断** RI 和 TI，'
         '> 而且**必须软件清零**——硬件不会帮你清。漏清 RI 会导致一退出中断就立刻再次进入，'
         '> 程序看起来像「卡死在中断里」，主循环一句都执行不到。\n\n'
         '发送那段 `while (!TI);` 是阻塞的：9600 bps 下发一个字节要等 1.04 ms，'
         '发一行 20 字节的日志就是 **20 ms**——这段时间里主循环什么都做不了。'
         '打印调试信息之所以经常把时序搞乱，原因就在这里。\n\n'
         '改成中断发送就不阻塞了：把数据丢进发送缓冲，由 TI 中断一个一个往外送。'
         '代价是要多一个缓冲区和「当前是否正在发送」的状态标志。'),
        ('## 三、环形缓冲区',
         '串口字节可能 burst 到达。用固定大小的环形缓冲：`head` 由中断写，`tail` 由主循环读。\n\n'
         '- 满时丢弃新字节并计数，便于发现溢出；\n'
         '- `head` 与 `tail` 用 `volatile`；\n'
         '- 帧解析按换行符或固定长度，不依赖「刚好读到一帧」。\n\n'
         '缓冲区要多大？按**最坏情况下主循环的响应时间**算：\n\n'
         '```text\n'
         '9600 bps → 每秒约 960 字节 → 每毫秒约 1 字节\n'
         '主循环最慢一轮 20 ms（比如刷一次屏）\n'
         '这期间最多来 20 字节 → 缓冲区至少 32 字节（取 2 的幂便于取模）\n'
         '```\n\n'
         '取 2 的幂还有个好处：`head = (head + 1) & (SIZE - 1)` 比 `% SIZE` 快得多，'
         '在 51 上尤其明显（它没有硬件除法）。\n\n'
         '**溢出一定要计数，不要静默丢弃。** 缓冲满了还往里塞，最省事的做法是丢掉新字节，'
         '但如果不记一笔，现场表现就是「偶尔少一帧数据」，查起来毫无头绪。'
         '加一个 `rx_overflow++`，再通过某个命令打印出来，这类问题就从「玄学」变成了「数字」。'),
        ('## 四、常见异常定位',
         '| 现象 | 常见原因 |\n| --- | --- |\n'
         '| 全是乱码 | 波特率不一致、晶振不匹配 |\n'
         '| 收到一半丢字节 | 中断里处理太久、缓冲区满 |\n'
         '| 发送卡死 | 没清 TI 或硬件流控未接 |\n'
         '| 完全没数据 | TX/RX 接反、没共地、REN 未置位 |'),
    ],
    fig(
        [(30, 68, 150, 48, 'PC / 传感器', 'TX → RX', 'b1'),
         (215, 68, 150, 48, '电平转换', 'TTL ↔ RS232', 'b2'),
         (400, 68, 150, 48, 'SBUF', 'RI / TI 标志', 'b3'),
         (585, 68, 145, 48, '环形缓冲', '中断写 / 主循环读', 'b5')],
        [(180, 92, 215, 92, 'l'), (365, 92, 400, 92, 'l'), (550, 92, 585, 92, 'l')],
        '图 1：串口数据链路，中断只负责把一个字节放进缓冲区',
        head='异步通信的前提是双方参数完全一致',
        foot='RI / TI 必须软件清零 · 电平必须匹配 · 接收必须有缓冲'),
    ('波特率误差会积累',
     ['11.0592 MHz 晶振常用于 51 串口，因为它能整除常见波特率，误差更小。',
      '12 MHz 也能通信，但某些波特率误差偏大，长帧时更容易出错。',
      '通信距离长时降低波特率、加屏蔽和共地，比调软件更管用。'],
     ('选晶振先看波特率', '做串口项目优先选 11.0592 MHz，能省掉大量“偶发乱码”问题。')),
    ['RI/TI 没清零导致反复进中断', 'TX/RX 直连 RS232 烧坏芯片', '中断里解析整帧导致丢字节',
     '缓冲区满了还继续写', '双方串口参数不一致'],
    [('51 串口的 RI 和 TI 为什么要软件清零？',
      '硬件只置位，不会自动清除；不清零会导致中断反复触发或发送永远“忙”。'),
     ('为什么接收中断里只搬一个字节？',
      '中断要短；把整帧解析放进中断会阻塞其他事件并造成丢字节，帧解析应在主循环完成。'),
     ('为什么 51 常用 11.0592 MHz 晶振？',
      '它能更精确地产生常见波特率，降低串口采样误差；12 MHz 在某些波特率下误差较大。'),
     ('串口全是乱码最先查什么？',
      '双方波特率与帧格式是否一致、晶振频率是否匹配、TX/RX 是否接反、是否共地。')],
)

write(
    'c51/display-bus', '基础', ['数码管', '矩阵键盘', 'I2C', 'SPI', '74HC595'],
    '数码管动态扫描、矩阵键盘行列扫描，以及用 IO 软件模拟 I2C/SPI 的基本思路。',
    '数码管、矩阵键盘与总线',
    ['数码管靠**动态扫描**省 IO：逐位点亮，利用视觉暂留形成“同时亮”。',
     '矩阵键盘用行列交叉定位按键；扫描与消抖要一起做。',
     '51 没有硬件 I2C/SPI 时，用普通 IO 模拟时序即可，关键是严格按手册的电平与边沿。'],
    [
        ('## 一、数码管动态扫描',
         '共阴极数码管：段线给高电平点亮，位选给低电平选中。每轮只点亮一位，延时 1～2 ms 后切下一位。\n\n'
         '- 扫描频率太低会闪烁；一般整屏刷新 50～100 Hz。\n'
         '- 段线串限流电阻，位选电流较大时加三极管或驱动芯片。\n'
         '- 切换位选前先关段线，避免“鬼影”。\n\n'
         + FIG_SCAN_GHOST + '\n\n'
         '鬼影的成因就是上图第二行：位选已经切到第 2 位了，段线上还留着第 1 位的数据，'
         '于是第 2 位在那一小段时间里显示了不属于它的内容。时间虽短，但肉眼能看出来——'
         '表现为暗淡的重影，而不是明显的错字。\n\n'
         '正确顺序是四步，缺一不可：\n\n'
         '```c\n'
         'SEG = 0x00;          // ① 关段（先灭）\n'
         'BIT_SEL = bit_tab[i]; // ② 切位选\n'
         'SEG = seg_tab[buf[i]];// ③ 送新段数据\n'
         '// ④ 保持 1~2 ms，下一轮再从 ① 开始\n'
         '```\n\n'
         '刷新率怎么定：整屏至少 50 Hz 才不闪，8 位数码管就是每秒扫 8×50 = 400 次，'
         '每位分到 1 / 400 = 2.5 ms。想更稳可以提到 100 Hz，每位 1.25 ms。'
         '**低于 50 Hz 肉眼就能看出闪烁**，尤其是余光扫过或者用手机拍的时候。\n\n'
         '> [!TIP] 亮度不够别靠延长点亮时间\n'
         '> 动态扫描下每位只亮 1/8 的时间，平均亮度天然只有静态的 1/8。'
         '> 想更亮要加大瞬时电流（减小限流电阻）并确认位选管能承受，而不是拉长每位的点亮时间——'
         '> 那会直接把刷新率拉低到闪烁。'),
        ('## 二、矩阵键盘',
         '4 行输出、4 列输入：逐行拉低，读列线。某列为低说明交叉点按键被按下。\n\n'
         '扫描周期 10 ms 左右；按键状态做两次确认，避免把抖动识别成多次按键。'),
        ('## 三、软件模拟 I2C',
         'I2C 只有两根线：SCL（时钟）与 SDA（数据）。主机控制时钟，数据在 SCL 高电平期间保持稳定，在 SCL 低电平时改变。\n\n'
         '关键时序：起始条件（SCL 高时 SDA 由高变低）、停止条件（SCL 高时 SDA 由低变高）、应答位（第 9 个时钟由从机拉低 SDA）。\n\n'
         '> [!TIP] 先写“按位发字节”\n> 把 `i2c_write_byte()` 与 `i2c_read_byte()` 写对，再谈寄存器读写；逻辑分析仪是验证时序最快的办法。'),
        ('## 四、软件模拟 SPI',
         'SPI 有四根线：SCK、MOSI、MISO、CS。主机产生时钟，在上升沿或下降沿采样，由 CPOL/CPHA 决定模式。\n\n'
         '与 I2C 相比，SPI 没有地址概念，靠 CS 选中从机；速度更快，但线更多，也没有内置应答机制。\n\n'
         '两者怎么选，看这张表：\n\n'
         '| 维度 | I2C | SPI |\n| --- | --- | --- |\n'
         '| 线数 | 2 根（SCL/SDA） | 4 根 + 每个从机一根 CS |\n'
         '| 寻址 | 7 位地址，总线上找 | 靠 CS 片选 |\n'
         '| 速度 | 100 k / 400 k 常见 | 几 MHz 到几十 MHz |\n'
         '| 应答 | 有 ACK，能知道对方在不在 | 无，发出去就不管了 |\n'
         '| 上拉 | 必须外接（开漏） | 不需要 |\n'
         '| 适合 | 传感器、EEPROM，慢速少量数据 | 屏幕、Flash，大批量数据 |\n\n'
         '一句话概括：**线少、要知道对方在不在、速度不高 → I2C；要快、数据量大 → SPI。**\n\n'
         '软件模拟时还有一个实际差别：I2C 要在每个字节后读 ACK，所以 SDA 要在输入输出之间来回切换；'
         'SPI 的 MOSI 和 MISO 是分开的两根线，方向固定，代码反而更简单。'
         '**第一次写软件模拟总线，建议先从 SPI 入手。**\n\n'
         '> [!TIP] CPOL / CPHA 记不住就看两件事\n'
         '> CPOL 决定**空闲时 SCK 是高还是低**，CPHA 决定**在第一个边沿还是第二个边沿采样**。'
         '> 四种组合里最常用的是模式 0（空闲低、第一个上升沿采样）。接错了现象很典型：'
         '> 数据整体错位一位，或者读回来全是 0x00 / 0xFF。'),
    ],
    fig(
        [(30, 65, 160, 50, '逐位扫描', '位选 + 段选', 'b1'),
         (225, 65, 150, 50, '1~2ms/位', '视觉暂留', 'b2'),
         (410, 65, 150, 50, '整屏刷新', '50~100 Hz', 'b3'),
         (595, 65, 135, 50, '关段再换位', '消除鬼影', 'b5')],
        [(190, 90, 225, 90, 'l'), (375, 90, 410, 90, 'l'), (560, 90, 595, 90, 'l')],
        '图 1：数码管动态扫描的节奏，刷新太慢会闪、切换不关段会有鬼影',
        head='省 IO 的代价是需要持续扫描',
        foot='I2C 看边沿与应答 · SPI 看 CPOL/CPHA 与 CS'),
    ('扫描是后台任务',
     ['动态扫描必须由定时中断或高频主循环保证，不能被长延时打断。',
      'I2C 总线空闲时 SCL/SDA 都应为高，需要上拉电阻；线长时降低速率。',
      'SPI 从机 CS 必须由主机控制，多个从机不能同时选中。'],
     ('先量时序再改代码', '软件模拟总线出问题时，逻辑分析仪一眼就能看出是起始条件、应答还是时钟极性错了。')),
    ['数码管刷新太慢导致闪烁', '切换位选前没关段线造成鬼影', 'I2C 没有上拉电阻',
     'SPI 模式与从机不匹配', '按键扫描与显示扫描互相阻塞'],
    [('数码管为什么要动态扫描？',
      '为了减少 IO 占用，逐位点亮并利用视觉暂留；整屏刷新通常保持 50～100 Hz 才不闪。'),
     ('动态扫描出现鬼影怎么处理？',
      '切换位选前先关闭段线，确认位选稳定后再送新段码。'),
     ('I2C 起始条件是什么？',
      'SCL 为高时 SDA 由高变低；停止条件则是 SCL 为高时 SDA 由低变高。'),
     ('SPI 与 I2C 的主要区别是什么？',
      'SPI 靠 CS 选从机、四线制、无应答、速度更快；I2C 两线制、按地址寻址、有应答、速率较低。')],
)

print('start + c51 done')
