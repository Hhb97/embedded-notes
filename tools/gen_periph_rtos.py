#!/usr/bin/env python3
"""生成「外设与协议」4 篇与「裸机与 RTOS」2 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只画单行方块流程图）。
# 规范见 WRITING_GUIDE.md：figure 内不能有空行，svg 不写 width/height，颜色只用 class。
FIG_SAMPLE_HOLD = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：源阻抗与采样电容决定了采样时间要留多久">
<text class="th" x="380" y="30" text-anchor="middle">采样时间够不够，取决于源阻抗</text>
<text class="ts" x="46" y="90" dominant-baseline="middle">信号源</text>
<line class="l" x1="106" y1="90" x2="150" y2="90"/>
<rect class="b1" x="150" y="76" width="70" height="28" rx="6"/>
<text class="ts" x="185" y="90" text-anchor="middle" dominant-baseline="middle">Rs</text>
<line class="l" x1="220" y1="90" x2="280" y2="90"/>
<rect class="b3" x="280" y="76" width="80" height="28" rx="6"/>
<text class="ts" x="320" y="90" text-anchor="middle" dominant-baseline="middle">采样开关</text>
<line class="l" x1="360" y1="90" x2="420" y2="90"/>
<circle class="bf" cx="420" cy="90" r="4"/>
<line class="l" x1="420" y1="90" x2="470" y2="90"/>
<rect class="b2" x="470" y="76" width="90" height="28" rx="6"/>
<text class="ts" x="515" y="90" text-anchor="middle" dominant-baseline="middle">ADC 内核</text>
<line class="l" x1="420" y1="90" x2="420" y2="118"/>
<rect class="b5" x="386" y="118" width="68" height="26" rx="6"/>
<text class="ts" x="420" y="131" text-anchor="middle" dominant-baseline="middle">Cs</text>
<line class="l" x1="420" y1="144" x2="420" y2="164"/>
<line class="l" x1="400" y1="164" x2="440" y2="164"/>
<line class="l" x1="407" y1="170" x2="433" y2="170"/>
<text class="ts" x="40" y="214" dominant-baseline="middle">Cs 电压</text>
<line class="ld" x1="130" y1="196" x2="660" y2="196"/>
<text class="ts" x="668" y="196" dominant-baseline="middle">目标值</text>
<line class="l" x1="130" y1="256" x2="190" y2="226"/>
<line class="l" x1="190" y1="226" x2="250" y2="208"/>
<line class="l" x1="250" y1="208" x2="340" y2="199"/>
<line class="l" x1="340" y1="199" x2="660" y2="196"/>
<line class="ld" x1="250" y1="188" x2="250" y2="268"/>
<text class="ts" x="250" y="282" text-anchor="middle">采样时间太短，这里就截断了</text>
<line class="ld" x1="430" y1="188" x2="430" y2="268"/>
<text class="ta" x="430" y="282" text-anchor="middle">留够时间，误差才可忽略</text>
<rect class="bg" x="40" y="292" width="680" height="24" rx="9"/>
<text class="ts" x="380" y="304" text-anchor="middle" dominant-baseline="middle">要充到 12 位精度（半个 LSB），需要约 9 个时间常数 τ = (Rs + Ron) × Cs</text>
</svg>
<figcaption>图 2：ADC 不是「瞬间读一下」，而是先给内部电容充电。源阻抗越大，这一步越慢</figcaption>
</figure>'''

FIG_SPI_MODES = '''<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：CPOL 与 CPHA 组合出的四种 SPI 模式">
<text class="th" x="380" y="30" text-anchor="middle">CPOL 定空闲电平，CPHA 定采第几个沿</text>
<text class="ts" x="40" y="84" dominant-baseline="middle">模式 0</text>
<text class="ts" x="130" y="84" dominant-baseline="middle">CPOL=0</text>
<line class="l" x1="210" y1="96" x2="240" y2="96"/>
<line class="l" x1="240" y1="96" x2="240" y2="66"/>
<line class="l" x1="240" y1="66" x2="280" y2="66"/>
<line class="l" x1="280" y1="66" x2="280" y2="96"/>
<line class="l" x1="280" y1="96" x2="320" y2="96"/>
<line class="l" x1="320" y1="96" x2="320" y2="66"/>
<line class="l" x1="320" y1="66" x2="360" y2="66"/>
<line class="l" x1="360" y1="66" x2="360" y2="96"/>
<line class="l" x1="360" y1="96" x2="400" y2="96"/>
<circle class="bf" cx="240" cy="81" r="4"/>
<circle class="bf" cx="320" cy="81" r="4"/>
<text class="ta" x="420" y="84" dominant-baseline="middle">空闲低，第一个（上升）沿采样</text>
<text class="ts" x="40" y="154" dominant-baseline="middle">模式 1</text>
<text class="ts" x="130" y="154" dominant-baseline="middle">CPOL=0</text>
<line class="l" x1="210" y1="166" x2="240" y2="166"/>
<line class="l" x1="240" y1="166" x2="240" y2="136"/>
<line class="l" x1="240" y1="136" x2="280" y2="136"/>
<line class="l" x1="280" y1="136" x2="280" y2="166"/>
<line class="l" x1="280" y1="166" x2="320" y2="166"/>
<line class="l" x1="320" y1="166" x2="320" y2="136"/>
<line class="l" x1="320" y1="136" x2="360" y2="136"/>
<line class="l" x1="360" y1="136" x2="360" y2="166"/>
<line class="l" x1="360" y1="166" x2="400" y2="166"/>
<circle class="bf" cx="280" cy="151" r="4"/>
<circle class="bf" cx="360" cy="151" r="4"/>
<text class="ta" x="420" y="154" dominant-baseline="middle">空闲低，第二个（下降）沿采样</text>
<text class="ts" x="40" y="224" dominant-baseline="middle">模式 2</text>
<text class="ts" x="130" y="224" dominant-baseline="middle">CPOL=1</text>
<line class="l" x1="210" y1="206" x2="240" y2="206"/>
<line class="l" x1="240" y1="206" x2="240" y2="236"/>
<line class="l" x1="240" y1="236" x2="280" y2="236"/>
<line class="l" x1="280" y1="236" x2="280" y2="206"/>
<line class="l" x1="280" y1="206" x2="320" y2="206"/>
<line class="l" x1="320" y1="206" x2="320" y2="236"/>
<line class="l" x1="320" y1="236" x2="360" y2="236"/>
<line class="l" x1="360" y1="236" x2="360" y2="206"/>
<line class="l" x1="360" y1="206" x2="400" y2="206"/>
<circle class="bf" cx="240" cy="221" r="4"/>
<circle class="bf" cx="320" cy="221" r="4"/>
<text class="ta" x="420" y="224" dominant-baseline="middle">空闲高，第一个（下降）沿采样</text>
<text class="ts" x="40" y="294" dominant-baseline="middle">模式 3</text>
<text class="ts" x="130" y="294" dominant-baseline="middle">CPOL=1</text>
<line class="l" x1="210" y1="276" x2="240" y2="276"/>
<line class="l" x1="240" y1="276" x2="240" y2="306"/>
<line class="l" x1="240" y1="306" x2="280" y2="306"/>
<line class="l" x1="280" y1="306" x2="280" y2="276"/>
<line class="l" x1="280" y1="276" x2="320" y2="276"/>
<line class="l" x1="320" y1="276" x2="320" y2="306"/>
<line class="l" x1="320" y1="306" x2="360" y2="306"/>
<line class="l" x1="360" y1="306" x2="360" y2="276"/>
<line class="l" x1="360" y1="276" x2="400" y2="276"/>
<circle class="bf" cx="280" cy="291" r="4"/>
<circle class="bf" cx="360" cy="291" r="4"/>
<text class="ta" x="420" y="294" dominant-baseline="middle">空闲高，第二个（上升）沿采样</text>
</svg>
<figcaption>图 2：实心点是采样时刻。接错模式的典型现象是数据整体错一位，或读回来全是 0x00 / 0xFF</figcaption>
</figure>'''

FIG_LP_MODES = '''<figure class="fig">
<svg viewBox="0 0 760 310" class="dg" role="img" aria-label="图 2：四级低功耗模式关掉的东西与唤醒代价">
<text class="th" x="380" y="30" text-anchor="middle">越省电，关掉的越多，醒来的代价越大</text>
<rect class="b2" x="40" y="56" width="680" height="40" rx="9"/>
<text class="tb" x="120" y="76" text-anchor="middle" dominant-baseline="middle">Run</text>
<text class="ts" x="430" y="76" text-anchor="middle" dominant-baseline="middle">全速运行 · 毫安到几十毫安 · 无需唤醒</text>
<rect class="b1" x="80" y="104" width="640" height="40" rx="9"/>
<text class="tb" x="150" y="124" text-anchor="middle" dominant-baseline="middle">Sleep</text>
<text class="ts" x="450" y="124" text-anchor="middle" dominant-baseline="middle">只停 CPU，外设全在 · 毫安级 · 任意中断立即唤醒</text>
<rect class="b3" x="120" y="152" width="600" height="40" rx="9"/>
<text class="tb" x="190" y="172" text-anchor="middle" dominant-baseline="middle">Stop</text>
<text class="ts" x="470" y="172" text-anchor="middle" dominant-baseline="middle">关主时钟，RAM 和寄存器还在 · 微安级 · 醒来要重配时钟</text>
<rect class="b4" x="160" y="200" width="560" height="40" rx="9"/>
<text class="tb" x="230" y="220" text-anchor="middle" dominant-baseline="middle">Standby</text>
<text class="ts" x="490" y="220" text-anchor="middle" dominant-baseline="middle">只剩备份域 · 亚微安级 · 醒来等于复位，RAM 全丢</text>
<rect class="bg" x="40" y="256" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="274" text-anchor="middle" dominant-baseline="middle">选哪一级看两个数：醒来的频率，和醒来需要恢复多少东西</text>
<text class="ts" x="380" y="292" text-anchor="middle" dominant-baseline="middle">秒级醒一次用 Stop；小时级醒一次才值得用 Standby，否则恢复的开销反而更费电</text>
</svg>
<figcaption>图 2：四级低功耗。往下每走一级省一个数量级，但要恢复的东西也多一层</figcaption>
</figure>'''

FIG_AB_SLOT = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：双页轮换写入在任何时刻掉电都能回退到上一份有效数据">
<text class="th" x="380" y="30" text-anchor="middle">双页轮换：任何时刻掉电都还有一份好的</text>
<text class="ts" x="40" y="86" dominant-baseline="middle">页 A</text>
<rect class="b2" x="120" y="66" width="260" height="40" rx="8"/>
<text class="ts" x="250" y="86" text-anchor="middle" dominant-baseline="middle">seq=7 · CRC 正确</text>
<rect class="bg" x="400" y="66" width="260" height="40" rx="8"/>
<text class="ts" x="530" y="86" text-anchor="middle" dominant-baseline="middle">保持不动</text>
<text class="ts" x="40" y="156" dominant-baseline="middle">页 B</text>
<rect class="bg" x="120" y="136" width="260" height="40" rx="8"/>
<text class="ts" x="250" y="156" text-anchor="middle" dominant-baseline="middle">seq=6 · 旧数据</text>
<rect class="b3" x="400" y="136" width="260" height="40" rx="8"/>
<text class="ts" x="530" y="156" text-anchor="middle" dominant-baseline="middle">擦除后写 seq=8，最后写 CRC</text>
<line class="la" x1="380" y1="156" x2="398" y2="156" marker-end="url(#arr-a)"/>
<line class="ld" x1="530" y1="110" x2="530" y2="132"/>
<text class="ts" x="40" y="222" dominant-baseline="middle">掉电时</text>
<rect class="b1" x="120" y="202" width="260" height="40" rx="8"/>
<text class="ts" x="250" y="222" text-anchor="middle" dominant-baseline="middle">A 完好 → 用 A（seq=7）</text>
<rect class="b1" x="400" y="202" width="260" height="40" rx="8"/>
<text class="ts" x="530" y="222" text-anchor="middle" dominant-baseline="middle">B 的 CRC 没写完 → 直接丢弃</text>
<rect class="bg" x="40" y="258" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="276" text-anchor="middle" dominant-baseline="middle">关键是写入顺序：数据先写，CRC 最后写——CRC 就是这一页的「提交标记」</text>
<text class="ts" x="380" y="294" text-anchor="middle" dominant-baseline="middle">读取时选 CRC 正确且 seq 最大的那一页，永远不会读到写了一半的内容</text>
</svg>
<figcaption>图 2：和数据库的两阶段提交是同一个思路——先写内容，最后一步才让它生效</figcaption>
</figure>'''

FIG_BLOCKING = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：阻塞延时与时间戳轮询在同一条时间轴上的差别">
<text class="th" x="380" y="30" text-anchor="middle">一个 delay 能把整条主循环拖垮</text>
<text class="ts" x="40" y="84" dominant-baseline="middle">阻塞写法</text>
<rect class="b2" x="140" y="66" width="60" height="34" rx="6"/>
<text class="ts" x="170" y="83" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b4" x="200" y="66" width="340" height="34" rx="6"/>
<text class="ts" x="370" y="83" text-anchor="middle" dominant-baseline="middle">delay_ms(100) 什么都不干</text>
<rect class="b2" x="540" y="66" width="60" height="34" rx="6"/>
<text class="ts" x="570" y="83" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b2" x="600" y="66" width="60" height="34" rx="6"/>
<text class="ts" x="630" y="83" text-anchor="middle" dominant-baseline="middle">串口</text>
<text class="ta" x="370" y="118" text-anchor="middle">这 100 ms 里按键按了也看不到，串口来了也接不住</text>
<text class="ts" x="40" y="174" dominant-baseline="middle">时间戳写法</text>
<rect class="b2" x="140" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="166" y="173" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b1" x="196" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="222" y="173" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b3" x="252" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="278" y="173" text-anchor="middle" dominant-baseline="middle">串口</text>
<rect class="b2" x="308" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="334" y="173" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b1" x="364" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="390" y="173" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b3" x="420" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="446" y="173" text-anchor="middle" dominant-baseline="middle">串口</text>
<rect class="b2" x="476" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="502" y="173" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b1" x="532" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="558" y="173" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b3" x="588" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="614" y="173" text-anchor="middle" dominant-baseline="middle">串口</text>
<text class="ta" x="390" y="208" text-anchor="middle">每一轮都很短，三件事看起来就是同时在跑</text>
<rect class="bg" x="40" y="236" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="254" text-anchor="middle" dominant-baseline="middle">改法只有一句：把「等 100 ms」换成「看看够不够 100 ms 了」</text>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">主循环一轮的时间决定了系统的响应上限——任何一个阻塞都会写进这个数</text>
</svg>
<figcaption>图 2：两种写法做的事一样多，差别只在主循环一轮要跑多久</figcaption>
</figure>'''

FIG_PRIO_INVERT = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：优先级反转的发生过程与优先级继承的修复效果">
<text class="th" x="380" y="30" text-anchor="middle">优先级反转：高任务被中任务间接挡住</text>
<text class="ts" x="40" y="80" dominant-baseline="middle">无继承</text>
<rect class="b1" x="130" y="62" width="110" height="32" rx="6"/>
<text class="ts" x="185" y="78" text-anchor="middle" dominant-baseline="middle">低：拿到锁</text>
<rect class="b3" x="240" y="62" width="200" height="32" rx="6"/>
<text class="ts" x="340" y="78" text-anchor="middle" dominant-baseline="middle">中：抢占，长时间占 CPU</text>
<rect class="b1" x="440" y="62" width="90" height="32" rx="6"/>
<text class="ts" x="485" y="78" text-anchor="middle" dominant-baseline="middle">低：放锁</text>
<rect class="b4" x="530" y="62" width="130" height="32" rx="6"/>
<text class="ts" x="595" y="78" text-anchor="middle" dominant-baseline="middle">高：终于能跑</text>
<line class="ld" x1="240" y1="52" x2="240" y2="104"/>
<text class="ta" x="240" y="44" text-anchor="middle">高任务在这里就绪了</text>
<text class="ts" x="400" y="120" text-anchor="middle">高任务白等了整整一个中任务的时间</text>
<text class="ts" x="40" y="180" dominant-baseline="middle">有继承</text>
<rect class="b1" x="130" y="162" width="110" height="32" rx="6"/>
<text class="ts" x="185" y="178" text-anchor="middle" dominant-baseline="middle">低：拿到锁</text>
<rect class="b2" x="240" y="162" width="150" height="32" rx="6"/>
<text class="ts" x="315" y="178" text-anchor="middle" dominant-baseline="middle">低：临时升到高优先级</text>
<rect class="b4" x="390" y="162" width="130" height="32" rx="6"/>
<text class="ts" x="455" y="178" text-anchor="middle" dominant-baseline="middle">高：拿到锁开跑</text>
<rect class="b3" x="520" y="162" width="140" height="32" rx="6"/>
<text class="ts" x="590" y="178" text-anchor="middle" dominant-baseline="middle">中：这时才轮到它</text>
<line class="ld" x1="240" y1="152" x2="240" y2="204"/>
<text class="ts" x="400" y="220" text-anchor="middle">低任务被「顶」上去，中任务抢不走，锁很快就还回来了</text>
<rect class="bg" x="40" y="248" width="680" height="62" rx="9"/>
<text class="ts" x="380" y="266" text-anchor="middle" dominant-baseline="middle">用 xSemaphoreCreateMutex() 而不是 Binary Semaphore，才有优先级继承</text>
<text class="ts" x="380" y="284" text-anchor="middle" dominant-baseline="middle">继承只是兜底：真正的解法是缩短临界区，持锁时绝不做耗时操作</text>
<text class="ts" x="380" y="302" text-anchor="middle" dominant-baseline="middle">更彻底的办法是把资源收敛到一个任务，别人通过队列请求，根本不抢锁</text>
</svg>
<figcaption>图 2：同样三个任务，有没有优先级继承，高优先级任务的延迟差一整个中任务</figcaption>
</figure>'''

write(
    'periph/adc-dma', '进阶', ['STM32', 'ADC', 'DMA', '采样', '参考电压'],
    'ADC 与 DMA 采样：分辨率、参考电压、采样时间与转换时间的关系，以及多通道循环采样的正确配置。',
    'ADC 与 DMA 采样',
    ['ADC 输出码值 = 输入电压 / 参考电压 × (2^位数 - 1)；参考电压不准，读数一定不准。',
     '采样时间太短会导致电容未充满，读数偏低；信号源阻抗越大，需要的采样时间越长。',
     '多通道连续采样交给 DMA，CPU 只处理一批完成后的数据。'],
    [
        ('## 一、先把参考电压搞清楚',
         '12 位 ADC、3.3 V 参考电压时，1 LSB ≈ 3.3 / 4095 ≈ 0.806 mV。若实际 VREF 是 3.2 V 而代码按 3.3 V 算，读数会整体偏差约 3%。\n\n'
         '精度要求高时：\n\n'
         '- 用外部基准源接到 VREF+；\n'
         '- 或测量内部参考电压反推 actual VDDA；\n'
         '- 在软件里做校准，而不是只调比例系数。'),
        ('## 二、采样时间不是越快越好',
         'ADC 内部有采样电容，需要时间通过信号源阻抗充电。源阻抗 10 kΩ 与 1 kΩ 所需采样时间完全不同。\n\n'
         '```c\nhadc.Init.SamplingTime = ADC_SAMPLETIME_71CYCLES_5;\n```\n\n'
         '读数跳动大、随通道变化偏移时，先增大采样时间，再考虑加跟随器。\n\n'
         + FIG_SAMPLE_HOLD + '\n\n'
         'ADC 不是「瞬间读一下电压」，而是先合上开关，让信号源通过 Rs 给内部采样电容 Cs 充电，充到位了再断开开关去量化。所以**采样时间不够 = 电容没充满 = 读数偏低**。\n\n'
         '要充到 12 位精度（误差小于半个 LSB），大约需要 9 个时间常数：\n\n'
         '```text\n'
         'τ = (Rs + Ron) × Cs，F1 的 Cs 约 8 pF、Ron 约 1 kΩ\n'
         'Rs = 1 kΩ   → τ ≈ 16 ns  → 需要约 0.15 µs\n'
         'Rs = 10 kΩ  → τ ≈ 88 ns  → 需要约 0.8 µs\n'
         'Rs = 100 kΩ → τ ≈ 808 ns → 需要约 7.3 µs\n'
         '```\n\n'
         '源阻抗每涨十倍，需要的采样时间也涨十倍。所以手册会给一个「最大允许源阻抗」，超过它之后无论采样时间设多长都不保证精度——这时要加**运放跟随器**把阻抗降下来。\n\n'
         '> [!WARNING] 多通道扫描时偏移会「串台」\n'
         '> 采样电容是所有通道共用的。上一个通道的残留电荷没放干净就会影响下一个通道，表现为「单独读某个通道是准的，一起扫就偏」。办法是把高阻通道的采样时间单独加长，或者在它前后各插一个接地的哑通道。'),
        ('## 三、多通道 DMA 循环采样',
         '配置要点：\n\n'
         '- 扫描模式开启，按 Rank 顺序排列通道；\n'
         '- DMA 设为循环模式，长度 = 通道数 × 每通道采样点数；\n'
         '- 用半传输/传输完成回调取数，不要在中断里做复杂运算。\n\n'
         '数据缓冲区要按「通道优先」还是「时间优先」排列，取决于 DMA 搬运顺序；取数前先确认。'),
        ('## 四、软件滤波怎么选',
         '| 方法 | 适合 | 代价 |\n| --- | --- | --- |\n'
         '| 滑动平均 | 白噪声、慢变化信号 | 有延迟，窗越大越明显 |\n'
         '| 中值滤波 | 偶发尖峰 | 排序开销 |\n'
         '| 一阶低通 | 连续量控制 | 参数需按采样率调 |\n\n'
         '> [!TIP] 先画波形再谈滤波\n> 用 DMA 采一批数据打到 PC 上看波形，比盲调滤波参数有效得多。'),
    ],
    fig(
        [(25, 68, 140, 46, '传感器', '模拟电压', 'b1'),
         (195, 68, 140, 46, '采样电容', '需要充电时间', 'b2'),
         (365, 68, 140, 46, 'ADC 转换', '分辨率 / VREF', 'b3'),
         (535, 68, 105, 46, 'DMA', '搬运结果', 'b5'),
         (665, 68, 70, 46, '滤波', '软件处理', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (640, 91, 665, 91, 'l')],
        '图 1：从模拟量到可用数据，每一步都会引入误差',
        head='ADC 的精度由参考电压、采样时间和信号源共同决定',
        foot='12 位 / 3.3V ≈ 0.806 mV 每 LSB · 采样不足会读数偏低'),
    ('VREF 与 VDDA 不一定相同',
     ['很多小封装 MCU 的 VREF+ 与 VDDA 内部相连，电源纹波会直接变成 ADC 噪声。',
      '电池供电时 VDDA 随电量下降，按固定 3.3 V 换算会得到错误读数。',
      'INTERNALREF 通道可用于反推实际参考电压，但要在芯片校准值有效时使用。'],
     ('先稳参考再谈位数', '16 位 ADC 配上 5% 的电源误差，实际精度可能还不如 10 位。')),
    ['采样时间设得过短', '参考电压与代码假设不一致', 'DMA 缓冲区排列顺序理解错',
     '在中断里做浮点滤波', '信号源阻抗过高且没有跟随器'],
    [('12 位 ADC、3.3 V 参考时 1 LSB 约多少？',
      '约 0.806 mV（3.3/4095）；参考电压偏差会直接变成比例误差。'),
     ('采样时间太短会怎样？',
      '采样电容未充满，读数偏低且随源阻抗变化；高阻抗信号源需要更长采样时间或跟随器。'),
     ('多通道 ADC 为什么要配 DMA？',
      '避免 CPU 逐次读取与搬运，DMA 可按扫描顺序把结果批量写入缓冲区，CPU 只处理成批数据。'),
     ('电池供电时 ADC 换算为什么要小心？',
      'VDDA 随电量下降，若仍按固定 3.3 V 换算会产生系统偏差；应测量内部参考反推实际电压。')],
)

write(
    'periph/i2c-spi', '进阶', ['STM32', 'I2C', 'SPI', '总线', '上拉电阻'],
    'STM32 硬件 I2C 与 SPI：地址与应答、时钟极性与相位、上拉电阻计算，以及总线锁死时的恢复方法。',
    'I2C 与 SPI 总线',
    ['I2C 两线、多从机按地址寻址、有应答；SPI 四线、靠 CS 选中、无应答但速度更高。',
     'I2C 是开漏总线，上拉电阻由总线电容和速率共同决定，不能随便焊一个。',
     'SPI 的 CPOL/CPHA 必须与从机一致，否则数据看似有波形但解不出来。'],
    [
        ('## 一、I2C 的地址与应答',
         '7 位地址常以 8 位形式写入（最低位为读写方向）。同一总线上地址不能冲突；地址冲突时用地址引脚或 I2C 多路复用器。\n\n'
         '每次传输 8 位后，接收方在第 9 个时钟拉低 SDA 作为 ACK。没有 ACK 时：\n\n'
         '- 从机未上电或地址写错；\n'
         '- 总线被占用；\n'
         '- SDA/SCL 接反或没共地。'),
        ('## 二、上拉电阻怎么估',
         '上拉电阻太小：电流大、功耗高；太大：上升沿太慢，高速时读取错误。\n\n'
         '经验范围：100 kHz 常用 4.7 kΩ，400 kHz 常用 2.2 kΩ；总线电容大时要减小电阻或降低速率。\n\n'
         '> [!NOTE] 线长是敌人\n> I2C 适合板内短距离。跨板、长线优先改用 UART、CAN 或加总线缓冲器。'),
        ('## 三、SPI 的四种模式',
         '| 模式 | CPOL | CPHA | 采样边沿 |\n| --- | --- | --- | --- |\n'
         '| 0 | 0 | 0 | 上升沿 |\n| 1 | 0 | 1 | 下降沿 |\n| 2 | 1 | 0 | 下降沿 |\n| 3 | 1 | 1 | 上升沿 |\n\n'
         '从机 datasheet 会标明模式。用逻辑分析仪看 SCK 空闲电平和采样边沿，能快速确认。\n\n'
         + FIG_SPI_MODES + '\n\n'
         '两个参数各管一件事，分开记就不会混：\n\n'
         '- **CPOL** 决定 SCK **空闲时**停在高还是低。逻辑分析仪上一看便知——片选拉低之后、第一个脉冲之前，SCK 是什么电平。\n'
         '- **CPHA** 决定在**第几个边沿**采样。CPHA=0 采第一个沿，CPHA=1 采第二个沿。\n\n'
         '「第一个沿」在 CPOL=0 时是上升沿、CPOL=1 时是下降沿，这就是为什么模式 0 和模式 3 都在上升沿采样，而两者空闲电平相反。**别背那张边沿表，记住上面两句就够了。**\n\n'
         '模式接错的现象很好认：\n\n'
         '| 现象 | 多半是 |\n| --- | --- |\n'
         '| 数据整体错一位（0x55 读成 0xAA） | CPHA 错了，采样差半个时钟 |\n'
         '| 读回来全是 0x00 或 0xFF | CPOL 错，或 CS 没拉低、MISO 没接 |\n'
         '| 低速能读、提速就错 | 模式是对的，问题在走线太长或边沿太软 |\n\n'
         '> [!TIP] 不确定就四种都试一遍\n'
         '> SPI 一共只有四种模式。写个循环把 0~3 轮一遍、每次读一下器件 ID，比反复核对手册时序图快得多，读到正确 ID 的那个就是对的。'),
        ('## 四、总线锁死与恢复',
         'I2C 从机在传输中途复位，可能把 SDA 一直拉低，总线锁死。恢复步骤：\n\n'
         '1. 先释放 SDA/SCL（改为输入或开漏高）；\n'
         '2. 手动产生 9 个 SCL 脉冲，让从机完成剩余时钟；\n'
         '3. 发停止条件；\n'
         '4. 重新初始化外设。\n\n'
         '软件复位 I2C 外设本身不够，因为总线电平由从机控制。'),
    ],
    fig(
        [(25, 66, 150, 48, 'I2C', 'SDA + SCL', 'b1'),
         (210, 66, 150, 48, '地址寻址', '7 位地址 + ACK', 'b2'),
         (395, 66, 150, 48, '上拉电阻', '2.2k / 4.7k', 'b3'),
         (580, 66, 155, 48, '速率', '100k / 400k', 'b5')],
        [(175, 90, 210, 90, 'l'), (360, 90, 395, 90, 'l'), (545, 90, 580, 90, 'l')],
        '图 1：I2C 的四个关键约束，上拉电阻与总线电容直接决定速率上限',
        head='I2C 省线，SPI 省事',
        foot='I2C 看 ACK 与上拉 · SPI 看 CPOL/CPHA 与 CS'),
    ('SPI 没有应答机制',
     ['SPI 从机不会告诉主机“收到没有”，要通过回读寄存器或状态引脚确认。',
      '多从机时 CS 必须互斥，两个从机同时驱动 MISO 会损坏输出级。',
      'DMA + SPI 时片选要手动控制，硬件 NSS 在复杂场景下不够灵活。'],
     ('ACK 是 I2C 的健康检查', '没有任何从机 ACK 时，先查地址和电源，再查上拉和接线。')),
    ['I2C 没有上拉电阻', '地址写成 8 位却当成 7 位', 'SPI 模式与从机不匹配',
     'I2C 跨长距离仍用 400 kHz', '多个 SPI 从机同时拉低 CS'],
    [('I2C 为什么需要上拉电阻？',
      'SDA/SCL 是开漏结构，只能主动拉低；高电平靠上拉电阻产生，阻值由总线电容和速率决定。'),
     ('I2C 地址冲突怎么办？',
      '用从机地址引脚改地址、使用 I2C 多路复用器，或把冲突设备分到不同总线。'),
     ('SPI 的 CPOL 和 CPHA 分别决定什么？',
      'CPOL 决定时钟空闲电平，CPHA 决定在哪个边沿采样；必须与从机 datasheet 一致。'),
     ('I2C 总线锁死如何恢复？',
      '释放总线后手动产生 9 个 SCL 脉冲让从机完成传输，再发停止条件并重新初始化外设。')],
)

write(
    'periph/rtc-lp', '进阶', ['STM32', 'RTC', '看门狗', '低功耗', '唤醒'],
    'RTC、独立看门狗与低功耗模式：低速时钟从哪来，停机与待机模式的区别，以及唤醒后哪些状态会丢。',
    'RTC、看门狗与低功耗',
    ['RTC 与独立看门狗通常由 LSE/LSI 低速时钟驱动，主时钟停止后仍能工作。',
     'STOP 模式保留 RAM 与寄存器，STANDBY 类似断电重启，只有备份域和 RTC 保持。',
     '低功耗设计的关键不是进入模式，而是**想清楚谁唤醒、唤醒后状态怎么恢复**。'],
    [
        ('## 一、低速时钟的选择',
         '- **LSE**：外部 32.768 kHz 晶振，精度高，适合 RTC 走时；\n'
         '- **LSI**：内部低速 RC，精度较低，但无需外部元件，适合看门狗。\n\n'
         'RTC 用 LSI 时，_day_ 累计误差可能达到几分钟；做时间戳时必须用 LSE 或定期校时。'),
        ('## 二、看门狗不是复位按钮',
         '独立看门狗（IWDG）由 LSI 驱动，一旦启动只能靠复位关闭。窗口看门狗（WWDG）要求在特定时间窗口内喂狗，能发现“跑得太快”或“卡在某处”。\n\n'
         '> [!CAUTION] 别在主循环里无脑喂狗\n> 卡死在某个任务里仍能喂狗时，看门狗失去意义。应在确认关键任务都完成后再喂，或由多个任务共同“签到”。\n\n'
         '「共同签到」具体怎么写：每个关键任务跑完一轮就置一个 bit，喂狗的地方检查这些 bit 是否都置上了，全到齐才喂，然后清零重来。\n\n'
         '```c\n'
         '#define TASK_ALL  (BIT_SENSOR | BIT_COMM | BIT_CTRL)\n'
         'volatile uint32_t alive;        // 各任务跑完一轮就 alive |= BIT_xxx\n'
         'if ((alive & TASK_ALL) == TASK_ALL) {\n'
         '    HAL_IWDG_Refresh(&hiwdg);\n'
         '    alive = 0;\n'
         '}\n'
         '```\n\n'
         '这样任何一个任务卡住，狗都喂不上，系统会复位——这才是看门狗该有的效果。\n\n'
         '超时时间怎么定：取**正常情况下最慢一轮的 2~3 倍**。定太短会在偶尔的长耗时操作（擦 Flash、长距离通信重试）时误复位；定太长则故障后迟迟不恢复。IWDG 由 LSI 驱动，而 LSI 的频率误差可能有 ±50%，所以余量要留够，别卡着算。\n\n'
         '> [!TIP] 复位原因要记下来\n'
         '> RCC 的复位标志寄存器能区分上电复位、引脚复位和看门狗复位。启动时读一次、存进日志再清掉，现场出问题时就能知道「到底是断电了还是被狗咬了」——这两者的排查方向完全不同。'),
        ('## 三、几种低功耗模式',
         '| 模式 | 保持内容 | 唤醒源 | 典型电流 |\n| --- | --- | --- | --- |\n'
         '| Sleep | 全部 RAM/寄存器 | 任意中断 | 毫安级 |\n'
         '| Stop | RAM/寄存器，时钟关闭 | 外部中断、RTC | 微安～几十微安 |\n'
         '| Standby | 仅备份域/RTC | RTC 闹钟、WKUP 引脚 | 亚微安级 |\n\n'
         '具体数值以芯片数据手册为准。\n\n'
         + FIG_LP_MODES + '\n\n'
         '选哪一级不是「越省越好」，要算一笔**总账**：醒来一次的恢复开销，乘以醒来的频率。\n\n'
         '```text\n'
         '设 Stop 模式 20 µA，Standby 2 µA，差 18 µA\n'
         '从 Standby 醒来等于复位，要重新初始化全部外设，按 50 ms × 10 mA 估\n'
         '一次恢复多花的电量 ≈ 0.5 mA·ms\n'
         '省下的 18 µA 要攒够这笔开销，需要约 28 秒\n'
         '```\n\n'
         '也就是说：**醒来间隔短于半分钟，用 Standby 反而更费电**。秒级唤醒的场合（比如每 5 秒采一次传感器）应该用 Stop——RAM 和寄存器都还在，醒来只要重配时钟，几百微秒就能接着干活。\n\n'
         'Standby 真正的用武之地是**小时级甚至天级**的唤醒：数据记录仪每小时记一次、遥控器放着不动等按键。这些场合恢复开销摊得足够薄，亚微安的静态电流才真正决定电池寿命。'),
        ('## 四、唤醒后要恢复什么',
         'Stop 模式下通常从断点继续执行；Standby 唤醒相当于复位，程序从头执行。因此：\n\n'
         '- 要把「上次为什么唤醒」写进备份寄存器；\n'
         '- 外设时钟与 GPIO 要重新初始化；\n'
         '- 对时间敏感的变量要用 RTC 时间戳重建，而不是假设连续性。'),
    ],
    fig(
        [(25, 68, 140, 46, 'Sleep', 'CPU 停 / 外设运行', 'b1'),
         (195, 68, 140, 46, 'Stop', 'RAM 保持', 'b2'),
         (365, 68, 140, 46, 'Standby', '仅备份域保持', 'b3'),
         (535, 68, 100, 46, '唤醒源', 'RTC / WKUP', 'b5'),
         (660, 68, 75, 46, '恢复', '重建状态', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (635, 91, 660, 91, 'l')],
        '图 1：越省电，唤醒后需要恢复的状态越多',
        head='低功耗不是“不开机”，而是“只留下必要状态”',
        foot='LSE 走时准 · LSI 喂狗省事 · Standby 等价于复位'),
    ('未用引脚也要处理',
     ['悬空输入会因噪声反复翻转，增加功耗；未用引脚应配置为模拟输入或明确上下拉。',
      '进入低功耗前关闭不用的外设时钟与 DMA。',
      '调试器连接状态下测得的电流通常偏大，量产功耗要用独立供电实测。'],
     ('先设计唤醒，再选模式', '选了 Standby 却没保存唤醒原因，设备会“醒来不知道自己该干什么”。')),
    ['RTC 用 LSI 做长期走时', '主循环无脑喂狗', 'Standby 唤醒后假设变量还在',
     '未用 GPIO 悬空', '带着调试器测待机电流'],
    [('LSE 与 LSI 分别适合什么？',
      'LSE 是外部 32.768 kHz 晶振，精度高，适合 RTC；LSI 是内部低速 RC，省元件，适合独立看门狗。'),
     ('Stop 与 Standby 的核心区别是什么？',
      'Stop 保留 RAM 与寄存器，唤醒后接着跑；Standby 类似断电重启，只有备份域和 RTC 保持。'),
     ('为什么不能在无脑主循环里喂狗？',
      '如果任务卡住但主循环仍在跑，喂狗会掩盖故障；应确认关键任务完成后再喂或使用多任务签到。'),
     ('Standby 唤醒后为什么要读备份寄存器？',
      'Standby 相当于复位，普通变量丢失；备份寄存器可以记录唤醒原因与必要状态。')],
)

write(
    'periph/storage', '进阶', ['STM32', 'Flash', 'EEPROM', '存储', '磨损均衡'],
    '片上 Flash、外部 EEPROM 与 FRAM 的取舍：写入粒度、擦除寿命、掉电一致性与参数存储的最小可靠方案。',
    'Flash、EEPROM 与数据存储',
    ['Flash 按页/扇区擦除，写前必须擦；EEPROM 可按字节改写，适合频繁小数据。',
     'Flash 有擦写次数限制，参数存储要做磨损均衡与双备份。',
     '掉电一致性靠「标记 + 校验 + 两区交替」，不能只写一个结构体就以为安全。'],
    [
        ('## 一、三种存储怎么选',
         '| 介质 | 写入粒度 | 特点 | 适合 |\n| --- | --- | --- | --- |\n'
         '| 片上 Flash | 页/扇区 | 容量大、需整页擦 | 固件、日志、冷数据 |\n'
         '| 外部 EEPROM | 字节 | 改写方便、寿命较高 | 配置参数、校准值 |\n'
         '| FRAM | 字节 | 写入快、几乎无限寿命 | 高频记录、掉电敏感数据 |\n\n'
         '> [!WARNING] 写 Flash 时不能执行 Flash 中的代码\n> 某些芯片在擦写期间不能从同一块 Flash 取指，需要把擦写函数放到 RAM 执行，或等待操作完成。'),
        ('## 二、参数存储的最小可靠方案',
         '用两个 Flash 页交替写入：\n\n'
         '1. 每页头部写 magic + 序号 + 长度 + CRC；\n'
         '2. 新数据写到序号更大的页；\n'
         '3. 页满时擦除旧页并写入；\n'
         '4. 读区时校验 CRC，失败则回退到另一页。\n\n'
         '这样即使写到一半掉电，另一页仍有上一份有效数据。\n\n'
         + FIG_AB_SLOT + '\n\n'
         '这套方案能成立，全靠一条**写入顺序**：数据先写，CRC 最后写。\n\n'
         'CRC 在这里不只是「校验数据有没有坏」，它还是这一页的**提交标记**——写完 CRC 之前，这一页在读取逻辑眼里就是无效的。所以不管掉电发生在擦除中、写数据中还是写 CRC 中，结果都一样：新页无效，旧页完好，系统回退到上一份参数。\n\n'
         '读取逻辑也就几行：\n\n'
         '```c\n'
         '// 两页都校验 CRC，在有效的里面挑 seq 最大的\n'
         'if (ok_a && ok_b) use = (seq_a > seq_b) ? A : B;\n'
         'else if (ok_a)    use = A;\n'
         'else if (ok_b)    use = B;\n'
         'else              use_defaults();   // 两页都坏，回出厂值\n'
         '```\n\n'
         '> [!IMPORTANT] seq 要处理回绕\n'
         '> 直接比大小，在 seq 溢出回到 0 时会判错。要么把 seq 设得足够宽（32 位，按每分钟写一次能用八千年），要么比较时用 `(int32_t)(seq_a - seq_b) > 0` 这种差值写法。\n\n'
         '这个思路和数据库的两阶段提交是一回事：**先把内容准备好，最后一个原子动作让它生效。**'),
        ('## 三、磨损均衡',
         '假设某参数每秒写一次，Flash 标称 1 万次擦写：单页只能撑约 3 小时。\n\n'
         '对策：\n\n'
         '- 把参数分散到多个槽位轮询写；\n'
         '- 只在值真正变化时写；\n'
         '- 高频变化的值先在 RAM 累积，低频落盘；\n'
         '- 确实需要高频记录时改用 FRAM。\n\n'
         '把寿命算成具体时间，就知道该用哪条对策：\n\n'
         '```text\n'
         '单页 1 万次擦写：\n'
         '  每秒写一次   → 10000 秒 ≈ 2.8 小时\n'
         '  每分钟写一次 → 10000 分 ≈ 7 天\n'
         '  每小时写一次 → 10000 时 ≈ 14 个月\n'
         '轮换 16 个槽位后，寿命各乘 16：每分钟写一次能撑约 110 天\n'
         '```\n\n'
         '光靠轮换还不够。**最有效的一条是「只在值真正变化时写」**——大多数参数其实很少变，加一句比较就能把写入次数降一两个数量级：\n\n'
         '```c\n'
         'if (memcmp(&new_cfg, &cur_cfg, sizeof(cfg_t)) != 0) {\n'
         '    save_config(&new_cfg);      // 只有真的变了才写\n'
         '}\n'
         '```\n\n'
         '真正高频的数据（比如每秒都在跳的运行时长、累计电量）不该直接落 Flash。常见做法是**在 RAM 里累加，定时或在掉电中断里落盘一次**：接一个大电容，检测到电源跌落就触发中断，趁电容的余电把最后一笔写进去。\n\n'
         '> [!TIP] FRAM 值不值得换\n'
         '> FRAM 的擦写寿命在 10^12 次量级，按每秒写一次能用三万年，而且按字节写、不用擦除页。代价是容量小、单价高。判断标准很简单：**如果算出来的 Flash 寿命撑不过产品设计寿命，就别想着用软件绕，直接换器件。**'),
        ('## 四、日志与掉电',
         '日志写入要包含时间戳、序号与校验。掉电后从最后一条完整记录恢复。\n\n'
         '不要用「写一半的结构体」作为有效数据；每条记录都应是自描述、可校验的最小单元。'),
    ],
    fig(
        [(30, 66, 150, 48, '参数变化', 'RAM 中缓存', 'b1'),
         (215, 66, 150, 48, '槽位 A', 'magic + CRC', 'b2'),
         (400, 66, 150, 48, '槽位 B', '交替写入', 'b3'),
         (585, 66, 145, 48, '读取', '选有效且更新', 'b5')],
        [(180, 90, 215, 90, 'l'), (365, 90, 400, 90, 'l'), (550, 90, 585, 90, 'l')],
        '图 1：双槽位交替写入，掉电时至少保留上一份完整数据',
        head='Flash 参数存储不是“写结构体”那么简单',
        foot='CRC 校验 · 序号比较 · 磨损均衡，三件事缺一不可'),
    ('写保护与读保护',
     ['读保护可防止固件被读出，但误配会导致芯片锁死，调试前要确认恢复方式。',
      '写保护可避免程序跑飞时误擦固件区，参数区与固件区要分区。',
      '擦除扇区前先确认地址范围，越界擦除会破坏固件。'],
     ('CRC 是最后一道保险', '没有校验时，半写入的数据会被当成有效参数，设备表现通常是“重启后配置乱了”。')),
    ['参数变化就立刻写 Flash', '只写一份参数没有备份', '不校验 CRC',
     '擦除 Flash 时没关中断或等待完成', '把日志和固件放在同一扇区'],
    [('Flash 与 EEPROM 的主要区别是什么？',
      'Flash 按页/扇区擦除、容量大、适合冷数据；EEPROM 可按字节改写、适合频繁小参数。'),
     ('为什么参数存储要用双备份？',
      '写到一半掉电时另一份仍完整；配合序号与 CRC 可以选出最新有效数据。'),
     ('怎样降低 Flash 磨损？',
      '只在值变化时写、多个槽位轮询、RAM 累积后低频落盘，或改用 FRAM。'),
     ('为什么写 Flash 要小心代码执行位置？',
      '部分芯片擦写期间不能从同一 Flash 取指，需要等待完成或把擦写函数放到 RAM。')],
)

write(
    'rtos/baremetal', '基础', ['裸机', '状态机', '超级循环', '定时调度', '非阻塞'],
    '裸机系统怎么写出可维护的结构：超级循环、事件标志与时间片调度，以及什么时候才该上 RTOS。',
    '裸机架构与状态机',
    ['裸机不等于混乱：用事件标志 + 状态机 + 定时调度，也能写出清晰的非阻塞程序。',
     '任何超过几毫秒的阻塞延时都会拖慢整个系统，按键扫描和显示刷新都不能等。',
     '当你需要抢占、任务隔离或复杂同步时，才考虑 FreeRTOS。'],
    [
        ('## 一、超级循环的问题',
         '最基础的 `while(1) { task1(); task2(); }` 能跑，但一旦某个任务里有 `delay_ms(100)`，其他任务就被迫等 100 ms。\n\n'
         '改进思路：把「等待」改成「记录时间戳」：\n\n'
         '```c\nif (tick_ms - last_key_tick >= 10) {\n    last_key_tick = tick_ms;\n    key_scan();\n}\n```\n\n'
         ' tick 由定时器中断提供，主循环只判断时间是否到。\n\n'
         + FIG_BLOCKING + '\n\n'
         '两种写法做的事情一样多，差别只在**主循环一轮要跑多久**。上面那条时间轴里，`delay_ms(100)` 把一轮拉长到 100 ms 以上，于是：按键在这段时间里按下又松开，程序完全不知道；串口来了几十个字节，缓冲区满了就丢。\n\n'
         '**主循环一轮的最长时间，就是整个系统的响应上限。** 这个数值得专门测一下：在循环开头翻转一个空闲 IO，用示波器量它的周期，最慢的那一轮一目了然。一般要控制在 10 ms 以内，按键和显示才跟手。\n\n'
         '> [!TIP] 时间戳比较要防回绕\n'
         '> `if (tick_ms - last >= 10)` 这种写法是对的——无符号数做减法，`tick_ms` 回绕时差值依然正确。写成 `if (tick_ms >= last + 10)` 就会在回绕时出错，现象是「连续跑了几十天之后某个任务不动了」。这类 bug 在实验室基本测不出来。'),
        ('## 二、事件标志与状态机',
         '中断只置事件位，主循环按状态机处理：\n\n'
         '- `EV_KEY_DOWN`：按键事件；\n'
         '- `EV_UART_FRAME`：收到一帧；\n'
         '- `EV_SENSOR_READY`：采样完成。\n\n'
         '状态机用显式状态（IDLE / WAITING / DONE）表达流程，比多个全局 flag 互相组合更容易推理。'),
        ('## 三、什么时候上 RTOS',
         '| 场景 | 裸机够不够 |\n| --- | --- |\n'
         '| 一两个外设、流程固定 | 够 |\n'
         '| 多个独立周期任务 | 勉强，需小心时间片 |\n'
         '| 需要抢占、任务隔离、队列与互斥 | 上 RTOS |\n'
         '| 涉及网络协议栈与文件系统 | 基本必须上 RTOS |\n\n'
         '见 [FreeRTOS：任务、同步与优先级反转](#/rtos/freertos)。'),
        ('## 四、时间基准要统一',
         '系统中应只有一个毫秒 tick 来源。多个模块各用自己的延时循环，时间关系就无法推理。\n\n'
         '> [!TIP] 用 tick 差而不是相等判断\n> `if (tick - last >= period)` 能容忍偶尔漏拍；`if (tick == last + period)` 在中断延迟后会直接错过。'),
    ],
    fig(
        [(25, 68, 140, 46, '定时器 tick', '1 ms 基准', 'b1'),
         (195, 68, 140, 46, '中断置标志', '不处理业务', 'b2'),
         (365, 68, 140, 46, '主循环', '按状态机处理', 'b3'),
         (535, 68, 100, 46, '外设', '显示 / 通信', 'b5'),
         (660, 68, 75, 46, '完成', '回到 IDLE', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (635, 91, 660, 91, 'l')],
        '图 1：裸机的推荐结构——中断只置标志，主循环用状态机消费事件',
        head='裸机也可以很优雅',
        foot='统一 tick · 非阻塞任务 · 显式状态，是三个支柱'),
    ('状态机比标志位组合好读',
     ['多个 flag 的组合会产生大量隐含状态，例如“按下了但还没松开又超时”。',
      '状态机把合法转移显式写出来，非法转移可以直接忽略或报错。',
      '每个状态都要有超时出口，否则系统可能永远停在中间状态。'],
     ('阻塞是裸机的隐形税', '一个 delay_ms(100) 会让所有其他任务的最坏响应时间增加 100 ms。')),
    ['在主循环里用长延时', '多个模块各维护自己的 tick', '中断里处理完整业务逻辑',
     '用多个 flag 组合出隐含状态', '状态机没有超时出口'],
    [('裸机程序中为什么要避免阻塞延时？',
      '阻塞会拖慢所有其他任务；应改为记录时间戳，由统一 tick 判断周期是否到达。'),
     ('事件标志与状态机怎么配合？',
      '中断只置事件标志，主循环根据当前状态消费事件并转移到下一状态，业务处理不再堆在中断里。'),
     ('什么时候应该引入 RTOS？',
      '需要抢占、任务隔离、队列/互斥、复杂同步，或要跑网络协议栈与文件系统时。'),
     ('为什么判断周期要用 tick 差而不是相等？',
      '中断延迟或偶尔漏拍时，相等判断会错过执行时机；差值判断只会在超过周期后补执行一次。')],
)

write(
    'rtos/freertos', '进阶', ['FreeRTOS', '任务', '调度', '队列', '优先级反转'],
    'FreeRTOS 的任务、调度与同步：优先级怎么定、队列与信号量怎么选，以及优先级反转为什么必须处理。',
    'FreeRTOS：任务、同步与优先级反转',
    ['任务是独立的执行流，调度器按优先级决定谁运行；高优先级任务就绪时会抢占低优先级。',
     '队列传数据、信号量传事件、互斥量保护共享资源；三者不可混用。',
     '优先级反转是高任务等低任务、低任务又被中任务抢占；互斥量的优先级继承是常见解法。'],
    [
        ('## 一、任务与栈',
         '每个任务有自己的栈，创建时指定栈深度（单位通常是 word）。栈太小会溢出，表现是随机复位或 HardFault。\n\n'
         '```c\nxTaskCreate(sensor_task, "sensor", 256, NULL, 3, NULL);\n```\n\n'
         '优先级数值越大优先级越高（FreeRTOS 约定）。高优先级任务如果一直就绪，低优先级任务会饿死。'),
        ('## 二、同步原语怎么选',
         '| 原语 | 传什么 | 适合 |\n| --- | --- | --- |\n'
         '| 队列 | 数据副本 | 传感器采样值、串口帧 |\n'
         '| 二值信号量 | 事件通知 | “按键按下了” |\n'
         '| 计数信号量 | 计数事件 | 累计若干次中断 |\n'
         '| 互斥量 | 共享资源保护 | I2C 总线、显示屏 |\n\n'
         '> [!WARNING] 中断里要用 FromISR 版本\n> 在 ISR 中调用 `xQueueSend()` 而不是 `xQueueSendFromISR()`，会导致调度器状态错误甚至崩溃。'),
        ('## 三、优先级反转',
         '典型场景：低优先级任务持有互斥量访问 I2C，高优先级任务就绪后等待该互斥量；中等优先级任务抢占了低任务，导致高任务间接等中任务。\n\n'
         '解法：\n\n'
         '- 使用带**优先级继承**的互斥量（`xSemaphoreCreateMutex()`）；\n'
         '- 缩短临界区，不要在持锁时做耗时操作；\n'
         '- 用队列把资源访问收敛到一个任务，彻底避免多任务抢锁。\n\n'
         + FIG_PRIO_INVERT + '\n\n'
         '它叫「反转」，是因为结果看起来像优先级被颠倒了：**高优先级任务实际上在等一个和它毫无关系的中优先级任务**。低任务拿着锁，高任务等锁，而中任务既不碰锁也不理会高任务，就这么一直占着 CPU。\n\n'
         '优先级继承的做法是：高任务来等锁时，**把持锁的低任务临时提到同样的优先级**。这样中任务抢不走 CPU，低任务很快跑完临界区把锁还出来，高任务的等待就被压缩成「一个临界区」的长度。\n\n'
         '> [!WARNING] 只有 Mutex 有继承，二值信号量没有\n'
         '> FreeRTOS 里 `xSemaphoreCreateBinary()` 和 `xSemaphoreCreateMutex()` 用起来几乎一样，但只有后者带优先级继承。拿二值信号量当互斥锁使，代码能跑，反转照样发生——而且只在特定时序下才出现，极难复现。\n\n'
         '不过继承只是**兜底**，不是解法。真正该做的是两件事：\n\n'
         '1. **缩短临界区**。持锁时只做必要的几行，绝不在里面打印日志、延时，或者去等另一个锁。\n'
         '2. **收敛资源**。让一个任务独占 I2C，其他任务通过队列发请求——没有竞争就没有反转，顺带也解决了总线的并发访问问题。\n\n'
         '第 2 条在实践中最省心：少一类锁，就少一整类难复现的时序 bug。'),
        ('## 四、时间与节拍',
         'FreeRTOS 的 `configTICK_RATE_HZ` 决定系统节拍，常见 1000 Hz。`vTaskDelay(pdMS_TO_TICKS(10))` 是相对延时，会因调度抖动累积误差。\n\n'
         '周期性任务用 `xTaskGetTickCount()` 记录目标时刻，计算绝对延时，能避免漂移。'),
    ],
    fig(
        [(25, 68, 140, 46, '高优先级任务', '等待互斥量', 'b1'),
         (195, 68, 140, 46, '中优先级任务', '抢占低任务', 'b2'),
         (365, 68, 140, 46, '低优先级任务', '持有互斥量', 'b3'),
         (535, 68, 105, 46, '优先级继承', '临时提升低任务', 'b5'),
         (665, 68, 70, 46, '解除阻塞', '高任务继续', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (640, 91, 665, 91, 'l')],
        '图 1：优先级反转的链条与优先级继承的介入点',
        head='抢占带来实时性，也带来新的复杂度',
        foot='队列传数据 · 信号量传事件 · 互斥量护资源'),
    ('临界区不是越长越安全',
     ['关中断或持锁时间越长，系统最坏响应时间越差。',
      '互斥量必须在所有路径上都释放，包括错误分支；用超时获取避免死锁。',
      '中断里不能申请互斥量，只能给出事件通知。'],
     ('任务划分看“变化原因”', '不同触发源、不同周期、不同实时性要求的逻辑，通常应该拆成不同任务。')),
    ['在 ISR 里调用非 FromISR API', '用信号量传数据导致数据被覆盖',
     '互斥量没有在所有路径释放', '所有任务都设成最高优先级', '高优先级任务里做长阻塞'],
    [('FreeRTOS 中队列与信号量怎么选？',
      '队列传数据副本，适合采样值或帧；信号量传事件，二值通知一次发生，计数累计多次。'),
     ('什么是优先级反转？',
      '高优先级任务等待低任务持有的资源，而低任务又被中任务抢占，导致高任务间接等待中任务。'),
     ('优先级继承解决什么问题？',
      '临时把持锁的低任务提升到等待者优先级，让它尽快释放资源，缩短反转持续时间。'),
     ('在中断中为什么必须用 FromISR 版本 API？',
      '普通 API 可能触发阻塞或调度器操作，在 ISR 上下文中会破坏调度状态。')],
)

print('periph + rtos done')
