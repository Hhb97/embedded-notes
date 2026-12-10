#!/usr/bin/env python3
"""生成「STM32 基础」5 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只画单行方块流程图）。
# 规范见 WRITING_GUIDE.md：figure 内不能有空行，svg 不写 width/height，颜色只用 class。
FIG_CLOCK_TREE = '''<figure class="fig">
<svg viewBox="0 0 760 340" class="dg" role="img" aria-label="图 2：F1 系列从 HSE 到各总线与定时器的时钟树">
<text class="th" x="380" y="30" text-anchor="middle">时钟树：8 MHz 进来，72 MHz 出去</text>
<rect class="b1" x="30" y="60" width="120" height="44" rx="9"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">HSE 8 MHz</text>
<line class="la" x1="150" y1="82" x2="172" y2="82" marker-end="url(#arr-a)"/>
<rect class="b2" x="176" y="60" width="106" height="44" rx="9"/>
<text class="ts" x="229" y="82" text-anchor="middle" dominant-baseline="middle">PLL ×9</text>
<line class="la" x1="282" y1="82" x2="304" y2="82" marker-end="url(#arr-a)"/>
<rect class="b3" x="308" y="60" width="146" height="44" rx="9"/>
<text class="ts" x="381" y="82" text-anchor="middle" dominant-baseline="middle">SYSCLK 72 MHz</text>
<line class="la" x1="454" y1="82" x2="476" y2="82" marker-end="url(#arr-a)"/>
<rect class="b1" x="480" y="60" width="110" height="44" rx="9"/>
<text class="ts" x="535" y="82" text-anchor="middle" dominant-baseline="middle">AHB /1</text>
<line class="la" x1="590" y1="82" x2="612" y2="82" marker-end="url(#arr-a)"/>
<rect class="b2" x="616" y="60" width="120" height="44" rx="9"/>
<text class="ts" x="676" y="82" text-anchor="middle" dominant-baseline="middle">HCLK 72 MHz</text>
<line class="l" x1="676" y1="104" x2="676" y2="130"/>
<line class="l" x1="250" y1="130" x2="676" y2="130"/>
<line class="la" x1="250" y1="130" x2="250" y2="154" marker-end="url(#arr-a)"/>
<line class="la" x1="560" y1="130" x2="560" y2="154" marker-end="url(#arr-a)"/>
<rect class="b4" x="170" y="156" width="160" height="44" rx="9"/>
<text class="ts" x="250" y="178" text-anchor="middle" dominant-baseline="middle">APB1 /2 → 36 MHz</text>
<rect class="b2" x="480" y="156" width="160" height="44" rx="9"/>
<text class="ts" x="560" y="178" text-anchor="middle" dominant-baseline="middle">APB2 /1 → 72 MHz</text>
<line class="la" x1="250" y1="200" x2="250" y2="224" marker-end="url(#arr-a)"/>
<line class="la" x1="560" y1="200" x2="560" y2="224" marker-end="url(#arr-a)"/>
<rect class="b3" x="160" y="226" width="180" height="46" rx="9"/>
<text class="ts" x="250" y="241" text-anchor="middle" dominant-baseline="middle">TIM2~7 时钟 ×2</text>
<text class="ta" x="250" y="259" text-anchor="middle" dominant-baseline="middle">= 72 MHz</text>
<rect class="b2" x="470" y="226" width="180" height="46" rx="9"/>
<text class="ts" x="560" y="241" text-anchor="middle" dominant-baseline="middle">TIM1/8 时钟 ×1</text>
<text class="ta" x="560" y="259" text-anchor="middle" dominant-baseline="middle">= 72 MHz</text>
<rect class="bg" x="40" y="286" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="304" text-anchor="middle" dominant-baseline="middle">APB 预分频不为 1 时，挂在它下面的定时器时钟会被自动倍频到 2 倍</text>
<text class="ts" x="380" y="322" text-anchor="middle" dominant-baseline="middle">所以 APB1 只有 36 MHz，TIM2~7 却是 72 MHz——PWM 频率算差一倍多半漏了这条</text>
</svg>
<figcaption>图 2：F1 的典型时钟树。注意最下面那层的 ×2，它是 PWM 频率算错的头号原因</figcaption>
</figure>'''

FIG_GPIO_MODES = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：八种 GPIO 模式按输入输出分成两组">
<text class="th" x="380" y="30" text-anchor="middle">八种模式，其实是两组各四种</text>
<rect class="bg" x="36" y="50" width="340" height="200" rx="10"/>
<text class="tb" x="206" y="74" text-anchor="middle" dominant-baseline="middle">输入（四种）</text>
<rect class="b1" x="52" y="88" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="105" text-anchor="middle" dominant-baseline="middle">浮空输入 · 外部已有确定电平才能用</text>
<rect class="b2" x="52" y="128" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="145" text-anchor="middle" dominant-baseline="middle">上拉输入 · 按键接地式，最常用</text>
<rect class="b1" x="52" y="168" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="185" text-anchor="middle" dominant-baseline="middle">下拉输入 · 按键接 VCC 式</text>
<rect class="b3" x="52" y="208" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="225" text-anchor="middle" dominant-baseline="middle">模拟输入 · ADC 专用，关掉数字输入</text>
<rect class="bg" x="384" y="50" width="340" height="200" rx="10"/>
<text class="tb" x="554" y="74" text-anchor="middle" dominant-baseline="middle">输出（四种）</text>
<rect class="b2" x="400" y="88" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="105" text-anchor="middle" dominant-baseline="middle">推挽输出 · 能拉能灌，驱动 LED</text>
<rect class="b4" x="400" y="128" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="145" text-anchor="middle" dominant-baseline="middle">开漏输出 · 只能灌，必须外部上拉</text>
<rect class="b5" x="400" y="168" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="185" text-anchor="middle" dominant-baseline="middle">复用推挽 · 交给外设，如 UART TX</text>
<rect class="b5" x="400" y="208" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="225" text-anchor="middle" dominant-baseline="middle">复用开漏 · 交给外设，如 I2C</text>
<rect class="bg" x="40" y="262" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="280" text-anchor="middle" dominant-baseline="middle">两个问题就能定下来：方向是进还是出，控制权在 CPU 还是在外设</text>
<text class="ts" x="380" y="298" text-anchor="middle" dominant-baseline="middle">只要引脚接了片上外设（UART、I2C、SPI、PWM），就必须选「复用」那两种</text>
</svg>
<figcaption>图 2：八种模式不用死记。先问方向，再问归谁管，剩下的只是推挽还是开漏</figcaption>
</figure>'''

FIG_NVIC_PRIO = '''<figure class="fig">
<svg viewBox="0 0 760 280" class="dg" role="img" aria-label="图 2：抢占优先级能打断，子优先级只决定排队顺序">
<text class="th" x="380" y="30" text-anchor="middle">抢占优先级能打断，子优先级只管排队</text>
<text class="ts" x="40" y="86" dominant-baseline="middle">抢占不同</text>
<rect class="bg" x="140" y="70" width="120" height="32" rx="7"/>
<text class="ts" x="200" y="86" text-anchor="middle" dominant-baseline="middle">主循环</text>
<rect class="b1" x="260" y="70" width="100" height="32" rx="7"/>
<text class="ts" x="310" y="86" text-anchor="middle" dominant-baseline="middle">A 执行</text>
<rect class="b4" x="360" y="70" width="120" height="32" rx="7"/>
<text class="ts" x="420" y="86" text-anchor="middle" dominant-baseline="middle">B 抢占</text>
<rect class="b1" x="480" y="70" width="100" height="32" rx="7"/>
<text class="ts" x="530" y="86" text-anchor="middle" dominant-baseline="middle">A 继续</text>
<rect class="bg" x="580" y="70" width="120" height="32" rx="7"/>
<text class="ts" x="640" y="86" text-anchor="middle" dominant-baseline="middle">主循环</text>
<line class="ld" x1="360" y1="56" x2="360" y2="110"/>
<text class="ta" x="360" y="48" text-anchor="middle">B 到达，立刻打断</text>
<text class="ts" x="40" y="176" dominant-baseline="middle">抢占相同</text>
<rect class="bg" x="140" y="160" width="120" height="32" rx="7"/>
<text class="ts" x="200" y="176" text-anchor="middle" dominant-baseline="middle">主循环</text>
<rect class="b1" x="260" y="160" width="160" height="32" rx="7"/>
<text class="ts" x="340" y="176" text-anchor="middle" dominant-baseline="middle">A 执行完</text>
<rect class="b2" x="420" y="160" width="160" height="32" rx="7"/>
<text class="ts" x="500" y="176" text-anchor="middle" dominant-baseline="middle">B 再执行</text>
<rect class="bg" x="580" y="160" width="120" height="32" rx="7"/>
<text class="ts" x="640" y="176" text-anchor="middle" dominant-baseline="middle">主循环</text>
<line class="ld" x1="330" y1="146" x2="330" y2="200"/>
<text class="ta" x="330" y="138" text-anchor="middle">B 到达，但要等</text>
<rect class="bg" x="40" y="214" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="232" text-anchor="middle" dominant-baseline="middle">抢占优先级决定「能不能打断」，子优先级只决定「同时挂起时谁先跑」</text>
<text class="ts" x="380" y="250" text-anchor="middle" dominant-baseline="middle">分组决定这两个字段各占几位，整个工程必须统一，中途改组等于把优先级全打乱</text>
</svg>
<figcaption>图 2：同样是「B 的优先级高」，两种配置下行为完全不同——区别只在抢占位</figcaption>
</figure>'''

FIG_PWM_WAVE = '''<figure class="fig">
<svg viewBox="0 0 760 360" class="dg" role="img" aria-label="图 2：计数器锯齿与 ARR、CCR 共同决定的 PWM 波形">
<text class="th" x="380" y="30" text-anchor="middle">ARR 定周期，CCR 定占空比</text>
<text class="ts" x="40" y="145" dominant-baseline="middle">计数器</text>
<line class="ld" x1="130" y1="90" x2="620" y2="90"/>
<text class="ta" x="628" y="90" dominant-baseline="middle">ARR = 999</text>
<line class="ld" x1="130" y1="145" x2="620" y2="145"/>
<text class="ta" x="628" y="145" dominant-baseline="middle">CCR = 500</text>
<line class="l" x1="140" y1="200" x2="300" y2="90"/>
<line class="ld" x1="300" y1="90" x2="300" y2="200"/>
<line class="l" x1="300" y1="200" x2="460" y2="90"/>
<line class="ld" x1="460" y1="90" x2="460" y2="200"/>
<line class="l" x1="460" y1="200" x2="620" y2="90"/>
<circle class="bf" cx="220" cy="145" r="4"/>
<circle class="bf" cx="380" cy="145" r="4"/>
<circle class="bf" cx="540" cy="145" r="4"/>
<line class="la" x1="140" y1="212" x2="300" y2="212"/>
<text class="ts" x="220" y="228" text-anchor="middle">一个周期 = (ARR+1) 个计数</text>
<text class="ts" x="40" y="260" dominant-baseline="middle">PWM 输出</text>
<line class="l" x1="140" y1="240" x2="220" y2="240"/>
<line class="l" x1="220" y1="240" x2="220" y2="280"/>
<line class="l" x1="220" y1="280" x2="300" y2="280"/>
<line class="l" x1="300" y1="280" x2="300" y2="240"/>
<line class="l" x1="300" y1="240" x2="380" y2="240"/>
<line class="l" x1="380" y1="240" x2="380" y2="280"/>
<line class="l" x1="380" y1="280" x2="460" y2="280"/>
<line class="l" x1="460" y1="280" x2="460" y2="240"/>
<line class="l" x1="460" y1="240" x2="540" y2="240"/>
<line class="l" x1="540" y1="240" x2="540" y2="280"/>
<line class="l" x1="540" y1="280" x2="620" y2="280"/>
<text class="ts" x="628" y="260" dominant-baseline="middle">50% 占空比</text>
<rect class="bg" x="40" y="294" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="312" text-anchor="middle" dominant-baseline="middle">计数器从 0 数到 ARR 再归零，CCR 就是输出翻转的那个刻度</text>
<text class="ts" x="380" y="330" text-anchor="middle" dominant-baseline="middle">改 CCR 只动占空比，改 ARR 会同时改掉频率和占空比——调亮度时别动 ARR</text>
</svg>
<figcaption>图 2：三个实心点是输出翻转的时刻。把 CCR 想成「锯齿上的一条横线」就不会记混</figcaption>
</figure>'''

FIG_CPU_LOAD = '''<figure class="fig">
<svg viewBox="0 0 760 306" class="dg" role="img" aria-label="图 2：轮询、中断与 DMA 三种收数据方式的 CPU 占用对比">
<text class="th" x="380" y="30" text-anchor="middle">收同样 100 字节，CPU 分别被占了多久</text>
<text class="ts" x="40" y="80" dominant-baseline="middle">轮询</text>
<rect class="b4" x="150" y="62" width="500" height="34" rx="7"/>
<text class="ts" x="400" y="79" text-anchor="middle" dominant-baseline="middle">CPU 全程死等，别的什么都做不了</text>
<text class="ts" x="40" y="150" dominant-baseline="middle">中断</text>
<rect class="b3" x="150" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="203" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="256" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="309" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="362" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="415" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="468" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="521" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="574" y="132" width="16" height="34" rx="4"/>
<rect class="b3" x="627" y="132" width="16" height="34" rx="4"/>
<text class="ts" x="651" y="150" dominant-baseline="middle">每字节打断一次</text>
<text class="ts" x="40" y="220" dominant-baseline="middle">DMA</text>
<rect class="b2" x="150" y="202" width="34" height="34" rx="6"/>
<rect class="b2" x="616" y="202" width="34" height="34" rx="6"/>
<text class="ts" x="400" y="219" text-anchor="middle" dominant-baseline="middle">搬运期间 CPU 完全空闲</text>
<text class="ts" x="192" y="192" text-anchor="middle">启动</text>
<text class="ts" x="633" y="192" text-anchor="middle">完成中断</text>
<rect class="bg" x="40" y="250" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="268" text-anchor="middle" dominant-baseline="middle">115200 bps 收 100 字节要 8.7 ms：轮询占满，中断进 100 次，DMA 只进 2 次</text>
<text class="ts" x="380" y="286" text-anchor="middle" dominant-baseline="middle">DMA 省的不是传输时间，是 CPU——数据照样走 8.7 ms，但这期间可以干别的</text>
</svg>
<figcaption>图 2：三条横轴长度一样，差别全在实心块的总面积——那才是 CPU 真正付出的代价</figcaption>
</figure>'''

write(
    'stm32/clock', '基础', ['STM32', '时钟树', 'PLL', 'HSI', 'HSE', '系统时钟'],
    'STM32 时钟树入门：HSI/HSE/PLL 与 AHB、APB 分频的关系，为什么外设「没反应」常常是时钟没开。',
    'STM32 选型与时钟树',
    ['STM32 上电默认用内部 HSI（常见 8 MHz）；要跑到最高主频需切到外部晶振并经 PLL 倍频。',
     '总线时钟分域：AHB 给核心与 DMA，APB1/APB2 给外设；不同系列上限不同，必须查手册。',
     '外设使用前要使能对应总线时钟，这是 HAL 项目里最常见的「代码没错但没反应」。'],
    [
        ('## 一、选型先看四件事',
         '| 维度 | 要看什么 | 常见选择 |\n| --- | --- | --- |\n'
         '| 内核与主频 | M0/M3/M4/M7，72/168/480 MHz | 学习用 F103/F401 足够 |\n'
         '| Flash / RAM | 决定能否跑 RTOS 与协议栈 | 至少 64 KB Flash、20 KB RAM 更从容 |\n'
         '| 外设数量 | ADC、定时器、串口、DMA 通道 | 按项目需求留 30% 余量 |\n'
         '| 封装与引脚 | 引脚数决定能接多少外设 | LQFP48 适合学习，LQFP100 适合项目 |\n\n'
         '> [!NOTE] 别只看主频\n> 主频高不等于项目做得快。DMA、中断优先级和外设能力往往更影响系统表现。'),
        ('## 二、时钟从哪来',
         '- **HSI**：内部 RC 振荡器，启动快、精度一般，常用于默认时钟。\n'
         '- **HSE**：外部晶振或时钟源，精度高，是 USB、串口等时序敏感外设的首选。\n'
         '- **PLL**：把输入时钟倍频到系统时钟。F1 系列常见配置是 HSE 8 MHz → PLL ×9 → 72 MHz。\n'
         '- **LSI / LSE**：低速时钟，给看门狗与 RTC 用，见 [RTC、看门狗与低功耗](#/periph/rtc-lp)。'),
        ('## 三、总线分频要一起看',
         '系统时钟 SYSCLK 经 AHB 分频给 HCLK，再经 APB1/APB2 分频给外设。F1 系列常见上限：APB1 36 MHz、APB2 72 MHz。\n\n'
         '定时器时钟还有一个细节：当对应 APB 预分频不为 1 时，定时器时钟会被倍频到 2 倍 APB 频率。计算 PWM 频率时要把这一点算进去，见 [定时器：PWM 与输入捕获](#/stm32/timer)。\n\n'
         + FIG_CLOCK_TREE + '\n\n'
         '这条倍频规则不是为了为难人，而是为了**让所有定时器都能跑满 72 MHz**。'
         'APB1 被限制在 36 MHz（总线上挂的外设扛不住更高），但挂在它上面的 TIM2~7 '
         '如果也只有 36 MHz，PWM 分辨率就白白少一半。于是硬件在定时器那一路单独加了个 ×2。\n\n'
         '记住一句话就够：**APB 分频系数只要不是 1，定时器时钟就是 APB 的两倍。**'
         '分频是 1 时则不倍频（APB2 正是这种情况，所以 TIM1 也是 72 MHz，和 TIM2~7 一样）。\n\n'
         '实际踩坑的样子是这样的：按 36 MHz 算出 PSC，烧进去发现 PWM 频率正好是期望值的两倍，'
         '或者串口波特率差一倍。**凡是「差整整一倍」，先查这里，不要怀疑计算公式。**\n\n'
         '> [!TIP] 不确定就让芯片自己告诉你\n'
         '> 调用 `HAL_RCC_GetPCLK1Freq()` 和 `HAL_RCC_GetSysClockFreq()` 打印出来，'
         '> 比翻手册快，也比凭记忆可靠。定时器那一路可以直接用 `HAL_RCC_GetPCLK1Freq() * 2` 验证。'),
        ('## 四、用 HAL 配置时钟',
         'CubeMX 生成的 `SystemClock_Config()` 做了四件事：使能 HSE、配置 PLL、切换 SYSCLK、设置各总线分频。\n\n'
         '```c\nRCC_OscInitTypeDef osc = {0};\nosc.OscillatorType = RCC_OSCILLATORTYPE_HSE;\nosc.HSE = RCC_HSE_ON;\nosc.PLL.PLLState = RCC_PLL_ON;\nosc.PLL.PLLSource = RCC_PLLSOURCE_HSE;\nosc.PLL.PLLMUL = RCC_PLL_MUL9;   // 8 MHz × 9 = 72 MHz\nHAL_RCC_OscConfig(&osc);\n```\n\n'
         '如果外部晶振没焊或参数不对，程序可能停在时钟切换处。调试时先确认 HSE 是否就绪，再怀疑业务逻辑。'),
    ],
    fig(
        [(25, 62, 130, 46, 'HSI / HSE', '8 MHz 时钟源', 'b1'),
         (185, 62, 120, 46, 'PLL', '倍频到 72 MHz', 'b2'),
         (335, 62, 120, 46, 'SYSCLK', '系统时钟', 'b3'),
         (490, 36, 120, 40, 'AHB → HCLK', '内核 / DMA', 'b5'),
         (490, 92, 120, 40, 'APB1 / APB2', '外设时钟', 'b5'),
         (640, 62, 100, 46, '外设', '需单独使能', 'b1')],
        [(155, 85, 185, 85, 'l'), (305, 85, 335, 85, 'l'),
         (455, 76, 490, 56, 'l'), (455, 94, 490, 112, 'l'), (610, 112, 640, 85, 'l')],
        '图 1：从时钟源到外设的路径，任何一级没打开，外设都“没反应”',
        head='时钟是 STM32 的第一张地图',
        foot='HSE 精度高 · PLL 提主频 · APB 分频决定外设上限'),
    ('定时器时钟有隐藏的倍频',
     ['当 APB 预分频大于 1 时，定时器时钟通常是 APB 时钟的 2 倍。',
      '算 PWM 频率前先确认定时器实际时钟源，不要直接用 APB 数值。',
      'USB 对时钟精度要求高，通常必须用 HSE 而非 HSI。'],
     ('PWM 频率算不对先查时钟', '同样的预分频和自动重装载值，定时器时钟不同，输出频率会差一倍。')),
    ['外设没用却忘了使能时钟', 'HSE 没起振就切换到 PLL', 'APB 分频超过手册上限',
     '用 HSI 做 USB 时钟', '算定时器频率时忽略倍频规则'],
    [('STM32 上电默认用什么时钟？',
      '通常使用内部 HSI（常见 8 MHz）；要跑更高主频需使能 HSE 并配置 PLL。'),
     ('为什么外设初始化后仍没反应？',
      '最常见原因是没有使能该外设所在的总线时钟；HAL 中对应 `__HAL_RCC_xxx_CLK_ENABLE()`。'),
     ('F1 系列常见的 HSE 8 MHz 经 PLL 到 72 MHz 怎么算？',
      'PLL 倍频系数设为 9，8 MHz × 9 = 72 MHz。'),
     ('USB 为什么通常必须用 HSE？',
      'USB 对时钟精度要求严格，内部 RC 振荡器精度不足，容易导致枚举失败或通信错误。')],
)

write(
    'stm32/gpio-hal', '基础', ['STM32', 'GPIO', 'HAL', 'LL', '推挽', '开漏'],
    'STM32 GPIO 的八种模式与 HAL 库封装：推挽、开漏、上拉下拉、复用功能，以及为什么 HAL 慢但好用。',
    'GPIO 与 HAL 库',
    ['GPIO 不只是高低电平：输入/输出、上拉/下拉、推挽/开漏、模拟与复用功能都要配置。',
     'HAL 提供可移植的统一接口；LL 库更接近寄存器，代码更小、更快但依赖具体系列。',
     '引脚复用冲突（同一个引脚被两个外设占用）是极常见的硬件“灵异事件”。'],
    [
        ('## 一、八种模式怎么记',
         '| 模式 | 典型用途 |\n| --- | --- |\n'
         '| 输入浮空 / 上拉 / 下拉 | 按键、外部数字信号 |\n'
         '| 模拟输入 | ADC 采样 |\n'
         '| 推挽输出 | LED、普通数字输出、SPI 时钟 |\n'
         '| 开漏输出 | I2C、电平转换、线与 |\n'
         '| 复用推挽 / 复用开漏 | 交给片上外设控制，如 UART、TIM、I2C |\n\n'
         '> [!TIP] 一句话区分\n> 普通模式由 CPU 写寄存器控制电平；复用模式由外设自动控制引脚。\n\n'
         + FIG_GPIO_MODES + '\n\n'
         '八种听起来多，其实问两个问题就定下来了：\n\n'
         '1. **方向是进还是出？** 进就在左边四种里挑，出就在右边四种里挑。\n'
         '2. **控制权归谁？** 归 CPU（你自己写 `HAL_GPIO_WritePin`）就用普通模式，'
         '归片上外设（UART、SPI、I2C、TIM）就必须用**复用**。\n\n'
         '剩下的只是推挽还是开漏。**推挽能主动拉高也能拉低；开漏只能拉低，高电平靠外部上拉。**'
         '所以 I2C 这种「谁都能把线拉低」的总线只能用开漏，而普通输出用推挽。\n\n'
         '最常见的配错有两个：\n\n'
         '- **把 UART 的 TX 配成普通推挽输出**。引脚是能动，但归 CPU 管，UART 外设根本驱动不了它，'
         '现象是「串口一个字节都发不出来，示波器上 TX 一直是高」。\n'
         '- **ADC 引脚没配成模拟输入**。数字输入缓冲没关掉，一方面会漏电影响采样精度，'
         '另一方面引脚电压在阈值附近时缓冲器反复翻转，徒增功耗。'),
        ('## 二、HAL 与 LL 的分工',
         '```c\nGPIO_InitTypeDef gpio = {0};\ngpio.Pin = GPIO_PIN_5;\ngpio.Mode = GPIO_MODE_OUTPUT_PP;\ngpio.Pull = GPIO_NOPULL;\ngpio.Speed = GPIO_SPEED_FREQ_LOW;\nHAL_GPIO_Init(GPIOA, &gpio);\nHAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);\n```\n\n'
         'HAL 的好处是系列间接口接近、CubeMX 能直接生成初始化；代价是函数调用与状态检查带来额外开销。\n\n'
         'LL 库提供更轻量的 `LL_GPIO_SetOutputPin()` 这类函数，适合时序敏感或代码体积紧张的场景。'),
        ('## 三、速度与驱动能力',
         'GPIO 速度档位控制的是输出驱动压摆率，不是“运行频率”。速度越高，边沿越陡、EMI 越大。\n\n'
         '- 普通 LED、继电器控制用低速即可；\n'
         '- SPI 时钟、PWM 输出按外设速率选档；\n'
         '- 长线或未良好端接时，过高的压摆率会带来振铃，见 [实时性、EMC 与可靠性](#/advanced/reliability)。'),
        ('## 四、复用冲突怎么排查',
         '同一个物理引脚可能被 UART、TIM、SPI 等多个外设复用。排查顺序：\n\n'
         '1. 查数据手册的引脚复用表；\n'
         '2. 在 CubeMX 看是否有橙色冲突提示；\n'
         '3. 用 `HAL_GPIO_DeInit()` 或重新分配引脚；\n'
         '4. 确认没有两处代码重复初始化同一个引脚。'),
    ],
    fig(
        [(30, 62, 150, 48, '引脚模式', '输入 / 输出 / 复用', 'b1'),
         (215, 62, 150, 48, 'HAL 初始化', 'Pin / Mode / Pull', 'b2'),
         (400, 62, 150, 48, '寄存器配置', 'MODER / OTYPER 等', 'b3'),
         (585, 62, 145, 48, '引脚电平', '读写 / 外设控制', 'b5')],
        [(180, 86, 215, 86, 'l'), (365, 86, 400, 86, 'l'), (550, 86, 585, 86, 'l')],
        '图 1：HAL 配置最终仍落到寄存器，理解这一层才能排查冲突',
        head='HAL 是封装，不是魔法',
        foot='复用冲突 · 速度档位 · 开漏上拉，是三个高频坑'),
    ('开漏一定要有上拉',
     ['I2C 用开漏是为了实现“线与”，总线上必须有上拉电阻。',
      '开漏输出高电平实际靠上拉拉起，上升沿速度受电阻和总线电容影响。',
      '未加上拉时，引脚永远读不到稳定的高电平。'],
     ('GPIO 速度不是运行频率', '速度档位调的是边沿压摆率，不是 MCU 主频。')),
    ['复用引脚被两个外设同时占用', '开漏输出没加上拉', '输入模式没配上下拉导致悬空',
     '把 GPIO 速度设得越高越好', '反复初始化同一引脚'],
    [('推挽与开漏的区别是什么？',
      '推挽能主动输出高低电平；开漏只能主动拉低，高电平靠外部上拉，适合 I2C 和电平转换。'),
     ('HAL 与 LL 库各适合什么场景？',
      'HAL 接口统一、CubeMX 支持好，适合快速开发与跨系列移植；LL 更接近寄存器，适合时序敏感和体积受限场景。'),
     ('GPIO 速度档位影响什么？',
      '影响输出压摆率与 EMI，不等于运行频率；长线过高的压摆率会产生振铃。'),
     ('引脚复用冲突怎么排查？',
      '查数据手册复用表、CubeMX 冲突提示，确认没有两处代码重复初始化同一引脚。')],
)

write(
    'stm32/nvic', '基础', ['STM32', 'NVIC', '中断', '优先级', 'EXTI'],
    'NVIC 与外部中断：抢占优先级、响应优先级、中断向量与 EXTI 线映射，以及中断里为什么不能做长任务。',
    'NVIC 与外部中断',
    ['NVIC 管理所有中断的使能与优先级；优先级分组决定「能否嵌套」与「同时到来谁先响应」。',
     'EXTI 把 GPIO 变化映射成中断事件；同一时刻多条 EXTI 线共享一个中断向量时要先判断来源。',
     '中断服务程序要短，复杂处理留给主循环或 RTOS 任务。'],
    [
        ('## 一、优先级分组',
         'NVIC 把优先级寄存器拆成抢占优先级与响应优先级（子优先级）：\n\n'
         '- **抢占优先级**不同：高优先级可以打断低优先级，形成嵌套；\n'
         '- **抢占相同、响应不同**：同时挂起时高响应先执行，但不能互相打断；\n'
         '- **完全相同**：按硬件中断号顺序响应。\n\n'
         '分组位设置（`NVIC_PRIORITYGROUP_x`）决定两种优先级各占几位，整个工程应统一设置，不要中途改。'),
        ('## 二、外部中断的配置',
         '外部中断链路是：GPIO 引脚 → SYSCFG 选择 EXTI 线 → EXTI 触发条件 → NVIC 使能。\n\n'
         '```c\nHAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0);\nHAL_NVIC_EnableIRQ(EXTI0_IRQn);\n```\n\n'
         '注意：**多个端口的同号引脚共用一条 EXTI 线**。PA0、PB0、PC0 只能有一个接到 EXTI0；配置时要通过 SYSCFG 选择。'),
        ('## 三、中断服务程序怎么写',
         '```c\nvoid EXTI0_IRQHandler(void) {\n    HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0);  // 清标志并回调\n}\n\nvoid HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {\n    if (GPIO_Pin == GPIO_PIN_0) event_flag = 1;\n}\n```\n\n'
         '回调里只置标志，不处理业务逻辑。共享标志加 `volatile`，多字节数据要在关中断或临界区里访问。'),
        ('## 四、常见异常',
         '| 现象 | 原因 |\n| --- | --- |\n'
         '| 中断进不去 | NVIC 没使能、EXTI 线映射错、触发条件不匹配 |\n'
         '| 反复进入中断 | 标志没清、按键抖动、电平一直有效 |\n'
         '| 高优先级没打断 | 抢占优先级设置相同 |\n'
         '| 随机复位 | 栈溢出、中断里调用不可重入函数 |\n\n'
         + FIG_NVIC_PRIO + '\n\n'
         '上面表格里「高优先级没打断」这一条，根源就在这张图：**只有抢占优先级不同才能打断**。'
         '两个中断抢占优先级相同、只是子优先级不同时，先来的那个会一直执行到结束，'
         '后来的只能排队——哪怕它子优先级更高。\n\n'
         '子优先级只在一种场合起作用：**两个中断同时挂起**，这时比子优先级决定谁先跑。'
         '它永远不会造成抢占。\n\n'
         '> [!WARNING] 分组必须全工程统一\n'
         '> `HAL_NVIC_SetPriorityGrouping()` 决定 4 个优先级位里有几位算抢占、几位算子优先级。'
         '> 如果某个库在初始化时又调了一次、改成了别的分组，之前配好的所有优先级含义都会变——'
         '> 现象是「明明设了高优先级却不抢占」，而代码看起来一点问题都没有。'
         '> 在 `main()` 里设一次，之后任何地方都不要再碰。'),
    ],
    fig(
        [(25, 68, 140, 46, 'GPIO 变化', '按键 / 传感器', 'b1'),
         (195, 68, 130, 46, 'EXTI', '边沿检测', 'b2'),
         (355, 68, 130, 46, 'NVIC', '优先级仲裁', 'b3'),
         (515, 68, 110, 46, 'ISR', '短小精悍', 'b5'),
         (655, 68, 80, 46, '主循环', '处理业务', 'b1')],
        [(165, 91, 195, 91, 'l'), (325, 91, 355, 91, 'l'),
         (485, 91, 515, 91, 'l'), (625, 91, 655, 91, 'l')],
        '图 1：外部中断从引脚到业务处理的完整路径',
        head='中断负责“发生了什么”，主循环负责“怎么处理”',
        foot='同号引脚共用 EXTI · 抢占优先级决定嵌套 · 标志必须清'),
    ('优先级分组要全局一致',
     ['工程中不同模块各自调用分组设置，最后生效的是最后一次调用，行为难以预测。',
      '按键消抖与显示扫描都靠定时中断时，要给它们不同的抢占优先级。',
      '高优先级中断里调用 `printf` 极易造成阻塞与重入问题。'],
     ('中断里只置标志', '中断越短，最坏响应时间越容易估算。')),
    ['NVIC 忘了使能', '多个同号引脚都配置成 EXTI0', '中断标志没清导致反复进入',
     '抢占优先级相同却期望嵌套', '在中断里做长延时或打印日志'],
    [('抢占优先级与响应优先级的区别是什么？',
      '抢占优先级不同才能形成中断嵌套；响应优先级只在同时挂起时决定先后顺序，不能互相打断。'),
     ('PA0 和 PB0 能同时接到 EXTI0 吗？',
      '不能。同号引脚共享一条 EXTI 线，需要通过 SYSCFG 选择其中一个端口。'),
     ('为什么中断服务程序要短？',
      '中断越长，系统最坏响应时间越难估计，还容易引发重入、栈溢出与优先级反转问题。'),
     ('中断反复进入最常见的原因是什么？',
      '中断标志没有清除，或按键抖动、电平一直有效导致边沿重复触发。')],
)

write(
    'stm32/timer', '基础', ['STM32', '定时器', 'PWM', '输入捕获', 'ARR', 'PSC'],
    'STM32 定时器：预分频与自动重装载决定频率，PWM 比较值决定占空比，输入捕获用时间戳测周期。',
    '定时器：PWM 与输入捕获',
    ['定时器频率 = 定时器时钟 / (PSC+1) / (ARR+1)；占空比 = CCR / (ARR+1)。',
     'PWM 模式 1 与模式 2 的有效电平相反，配置错误会看到“反相”的波形。',
     '输入捕获记录边沿时刻，两次捕获之差就是周期，避免在主循环里轮询。'],
    [
        ('## 一、先算频率再写代码',
         '假设定时器时钟 72 MHz，想要 1 kHz PWM：\n\n'
         '- 取 PSC = 72 - 1，得到计数时钟 1 MHz；\n'
         '- ARR = 1000 - 1，得到 PWM 频率 1 kHz；\n'
         '- 50% 占空比时 CCR = 500。\n\n'
         '> [!CAUTION] 记得 APB 倍频\n> 若 APB 预分频不为 1，定时器时钟是 APB 时钟的 2 倍。算出来差一倍时先查这里。\n\n'
         + FIG_PWM_WAVE + '\n\n'
         '把 CCR 想成「画在锯齿上的一条横线」，三个寄存器的分工就清楚了：\n\n'
         '- **PSC** 决定锯齿爬升的快慢（计数时钟 = 定时器时钟 / (PSC+1)）；\n'
         '- **ARR** 决定锯齿的高度，也就是一个周期有多少个计数；\n'
         '- **CCR** 是那条横线的高度，计数器穿过它的时候输出翻转。\n\n'
         '由此可得两条实用结论。**调占空比只改 CCR**——改 ARR 会同时改掉频率，'
         '调 LED 亮度时动 ARR 会让 PWM 频率跟着变，低到一定程度就看得见闪。'
         '**分辨率由 ARR 决定**：ARR=999 时有 1000 级，ARR=99 时只有 100 级，'
         '所以想要细腻的调光，宁可 PSC 小一点、ARR 大一点。\n\n'
         '两个约束一起看：`PWM 频率 = 定时器时钟 / ((PSC+1) × (ARR+1))`。'
         '频率定死之后，PSC 和 ARR 是此消彼长的——**在频率允许的范围内，把 ARR 取到最大，'
         '分辨率就最高**。72 MHz 下做 1 kHz PWM，PSC=0、ARR=71999 能给到 72000 级，'
         '远好于 PSC=71、ARR=999 的 1000 级。'),
        ('## 二、PWM 输出',
         '```c\nTIM_OC_InitTypeDef oc = {0};\noc.OCMode = TIM_OCMODE_PWM1;\noc.Pulse = 500;\noc.OCPolarity = TIM_OCPOLARITY_HIGH;\nHAL_TIM_PWM_ConfigChannel(&htim, &oc, TIM_CHANNEL_1);\nHAL_TIM_PWM_Start(&htim, TIM_CHANNEL_1);\n```\n\n'
         '舵机常用 50 Hz（20 ms 周期），脉宽 0.5～2.5 ms；直流电机常用几千 Hz。频率选错，舵机会抖、电机会有啸叫。'),
        ('## 三、输入捕获测周期',
         '输入捕获在边沿到来时把当前计数值锁存到 CCR。连续两次上升沿之差就是周期（注意计数器溢出时加一圈 ARR）。\n\n'
         '应用：测转速（霍尔传感器）、测脉冲宽度（红外接收）、解码正交编码器。\n\n'
         '> [!TIP] 用 DMA 搬捕获值\n> 高频脉冲下中断可能来不及，用 DMA 把多次捕获值批量搬走更稳。\n\n'
         '「溢出要加一圈」说起来容易，写起来最容易错。正确做法是**同时开更新中断**，用一个变量记溢出次数：\n\n'
         '```c\n'
         'volatile uint32_t ovf;            // 更新中断里 ovf++\n'
         'uint32_t total = ovf * (ARR + 1) + cur_ccr;\n'
         'uint32_t period = total - last_total;\n'
         '```\n\n'
         '关键是**读 CCR 和读溢出计数之间不能被打断**，否则可能凑出「旧的溢出数 + 新的 CCR」，算出来的周期会突然冒出一个离谱的值。现象很典型：测转速时偶尔跳一个几倍大的数。\n\n'
         '量程也要先算一遍。定时器时钟 72 MHz、PSC=71 时计数时钟 1 MHz，16 位计数器一圈 65.5 ms：\n\n'
         '```text\n'
         '不处理溢出时最长只能测 65.5 ms  →  最低约 15 Hz\n'
         '分辨率 1 µs，测 1 kHz（1000 µs）精度 0.1%，够用\n'
         '测 100 kHz（10 µs）只有 10 个计数，精度 10%，太粗\n'
         '```\n\n'
         '所以**高频信号要减小 PSC 提高计数时钟，低频信号要处理溢出**，两头实在兼顾不了就换一个 32 位的定时器（TIM2 / TIM5）。'),
        ('## 四、定时中断 vs 软件延时',
         '| 方式 | 优点 | 缺点 |\n| --- | --- | --- |\n'
         '| `HAL_Delay` | 简单 | 阻塞，无法并行 |\n'
         '| 定时器中断 | 时序精确、可与主循环并行 | 需要管理标志与优先级 |\n'
         '| 定时器 + DMA | 适合周期波形与批量采样 | 配置复杂 |\n\n'
         '多外设项目里应逐步从 `HAL_Delay` 迁到中断或状态机，见 [裸机架构与状态机](#/rtos/baremetal)。'),
    ],
    fig(
        [(30, 68, 150, 48, '定时器时钟', '72 MHz', 'b1'),
         (215, 68, 150, 48, '预分频 PSC', '计数时钟 1 MHz', 'b2'),
         (400, 68, 150, 48, 'ARR = 999', '周期 1 kHz', 'b3'),
         (585, 68, 145, 48, 'CCR = 500', '占空比 50%', 'b5')],
        [(180, 92, 215, 92, 'l'), (365, 92, 400, 92, 'l'), (550, 92, 585, 92, 'l')],
        '图 1：从定时器时钟到 PWM 波形，四个数字决定输出',
        head='PWM 频率看 PSC 与 ARR，占空比看 CCR',
        foot='APB 倍频 · PWM 模式极性 · 捕获溢出，是三个易错点'),
    ('PWM 模式极性会反相',
     ['PWM1 与 PWM2 在计数前半段的有效电平相反，肉眼看到的是「控制反向」。',
      '舵机对脉宽敏感而不是占空比百分比，频率必须接近 50 Hz。',
      '输入捕获跨越 ARR 溢出时，周期计算要加上溢出次数。'],
     ('先量波形再调参数', '逻辑分析仪量频率和脉宽，比反复改 CCR 猜快得多。')),
    ['算 PWM 频率时忽略 APB 倍频', '舵机用了 1 kHz 而不是 50 Hz', 'PWM 模式极性配反',
     '输入捕获没处理计数器溢出', '在中断里改 ARR 造成波形跳变'],
    [('定时器时钟 72 MHz，PSC=71、ARR=999 时 PWM 频率是多少？',
      '计数时钟 1 MHz，ARR+1=1000，频率 1 kHz；CCR=500 时占空比 50%。'),
     ('为什么算出来频率差一倍？',
      '可能忽略了 APB 预分频不为 1 时定时器时钟被倍频到 2 倍 APB 频率的规则。'),
     ('舵机控制为什么常用 50 Hz？',
      '舵机按 20 ms 周期内的脉宽（常见 0.5～2.5 ms）定位，频率偏离会导致抖动或无法到位。'),
     ('输入捕获如何测周期？',
      '记录连续同边沿的捕获值之差；若计数器在两次捕获间溢出，要加上溢出次数乘以 ARR。')],
)

write(
    'stm32/usart-dma', '基础', ['STM32', 'USART', 'DMA', '空闲中断', '串口'],
    'USART 加 DMA：让串口接收不丢字节，用空闲中断判断一帧结束，以及 DMA 传输中必须注意的缓冲区生命周期。',
    'USART 与 DMA',
    ['中断逐字节接收在高波特率下会压垮 CPU；DMA 负责搬字节，CPU 只处理“一帧到了”。',
     '串口空闲中断（IDLE）是判断帧结束的常用手段，适合变长帧。',
     'DMA 正在使用的缓冲区不能释放或复用，否则会写到一半被改掉。'],
    [
        ('## 一、为什么需要 DMA',
         '115200 波特率下每秒约 11.5 KB，平均 87 us 一个字节。若每个字节都进中断，CPU 负担很重。\n\n'
         'DMA 的配置思路：\n\n'
         '- 源地址：串口数据寄存器；目标地址：接收缓冲区；\n'
         '- 方向：外设到内存；长度：缓冲区大小；\n'
         '- 模式：循环模式（持续接收）或普通模式（一次接收）。\n\n'
         + FIG_CPU_LOAD + '\n\n'
         '三种方式的差别用一组数字最清楚。115200 bps 下收 100 字节：\n\n'
         '```text\n'
         '传输本身耗时 = 100 × 10 位 / 115200 ≈ 8.7 ms（三种方式都一样）\n'
         '轮询：CPU 被占满 8.7 ms\n'
         '中断：进 100 次 ISR，每次按 2 µs 算，占 0.2 ms\n'
         'DMA ：进 2 次中断（启动 + 完成），占几微秒\n'
         '```\n\n'
         '**DMA 省的不是传输时间，是 CPU 时间。** 数据照样要在线上走 8.7 ms，'
         '但这 8.7 ms 里 CPU 可以去刷屏、跑控制算法，而不是守着一个寄存器。\n\n'
         '什么时候值得上 DMA，有个粗略的界：\n\n'
         '| 场景 | 建议 |\n| --- | --- |\n'
         '| 几十字节、低波特率、偶尔发一次 | 中断就够，DMA 配置成本不划算 |\n'
         '| 连续数据流、波特率 ≥ 115200 | 用 DMA |\n'
         '| 高波特率 + CPU 还要干别的 | 必须用 DMA，否则中断会把主循环挤死 |\n\n'
         '> [!WARNING] 波特率越高，中断方式越危险\n'
         '> 921600 bps 下每 10.8 µs 就来一个字节。如果 ISR 本身要 3 µs，'
         '> 光串口中断就吃掉近 30% 的 CPU；再叠加一个优先级更高的中断，就会开始丢字节。'
         '> 这类问题在低波特率测试时完全看不出来。'),
        ('## 二、IDLE 中断判断帧结束',
         '变长帧不知道什么时候结束。开启串口空闲中断后，总线空闲一个字符时间就触发，此时读取 DMA 已写入的字节数：\n\n'
         '```c\nuint32_t len = RX_SIZE - __HAL_DMA_GET_COUNTER(&hdma_usart1_rx);\nprocess_frame(rx_buf, len);\n```\n\n'
         '处理完要重新启动 DMA（普通模式）或重置计数器（循环模式），否则下一帧数据位置会错。'),
        ('## 三、发送也要用 DMA',
         '长包发送用 DMA 可以避免 CPU 死等 `TXE`。注意：\n\n'
         '- 发送缓冲区必须是全局或静态的，不能是马上返回的局部变量；\n'
         '- 用 `HAL_UART_Transmit_DMA()` 后，要等传输完成回调再复用缓冲区；\n'
         '- 连续多次发送要排队，不能在前一次未完成时覆盖缓冲区。'),
        ('## 四、错误处理',
         '| 标志 | 含义 | 处理 |\n| --- | --- | --- |\n'
         '| ORE | 溢出错误 | DMA 没及时取走，需清标志并考虑增大缓冲 |\n'
         '| FE | 帧错误 | 波特率或线材问题 |\n'
         '| PE | 校验错误 | 双方校验位不一致 |\n\n'
         '> [!WARNING] 错误标志会阻塞后续接收\n> STM32 的 USART 在错误标志未清除时可能停止接收，务必在错误回调里读取并清除。'),
    ],
    fig(
        [(25, 68, 140, 46, '串口引脚', 'RX / TX', 'b1'),
         (195, 68, 140, 46, 'USART', 'IDLE 标志', 'b2'),
         (365, 68, 140, 46, 'DMA', '搬字节到缓冲', 'b3'),
         (535, 68, 105, 46, '帧解析', '主循环', 'b5'),
         (665, 68, 70, 46, '业务', '处理', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (640, 91, 665, 91, 'l')],
        '图 1：DMA 负责搬字节，IDLE 负责报“一帧结束”，CPU 只做解析',
        head='高波特率下逐字节中断会压垮 CPU',
        foot='缓冲区生命周期 · 重新使能 DMA · 清错误标志，是三个高频坑'),
    ('循环 DMA 要自己算长度',
     ['循环模式下 DMA 计数器会绕回，帧长要用「写入位置与上次位置之差」计算。',
      '缓冲区大小取 2 的幂，取模运算可以用位与替代，效率更高。',
      '帧解析要处理“跨越缓冲区末尾”的情况，别假设一帧一定连续存放。'],
     ('IDLE 不是帧协议', 'IDLE 只说明总线空闲，若协议本身允许帧内间隔，就不能只用 IDLE 断帧。')),
    ['DMA 缓冲区用局部变量', 'IDLE 后没重新启动 DMA', 'ORE 标志没清导致后续收不到',
     '把 IDLE 当成所有协议的帧边界', '发送时覆盖尚未完成的缓冲区'],
    [('为什么高波特率下要用 DMA？',
      '逐字节中断频率太高会占用大量 CPU；DMA 负责搬字节，CPU 只在整帧到达时处理。'),
     ('IDLE 中断的作用是什么？',
      '检测总线空闲，常用于变长帧的帧结束判断；此时读取 DMA 计数器可得本帧长度。'),
     ('DMA 发送缓冲区为什么不能是局部变量？',
      '函数返回后局部变量失效，DMA 仍可能正在读取该地址，导致数据错乱。'),
     ('收不到后续数据时应检查哪些错误标志？',
      'ORE（溢出）、FE（帧错误）、PE（校验错误）；未清除时 USART 可能停止接收。')],
)

print('stm32 done')
