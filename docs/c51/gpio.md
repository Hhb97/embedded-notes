---
level: 基础
tags: [51, GPIO, LED, 按键, 消抖]
summary: 从点亮 LED 到读取按键：理解 51 的准双向 IO、灌电流能力，以及为什么按键必须消抖。
---

# GPIO：LED 与按键

> [!ABSTRACT] 一句话版本
> - 51 的 P0 口是开漏结构，需要上拉电阻；P1/P2/P3 内部有上拉。
> - 灌电流能力通常强于拉电流，LED 常接成「IO 低电平点亮」。
> - 机械按键在闭合/断开时会抖动 5～20 ms，必须做硬件或软件消抖。

## 一、点亮 LED

典型接法：LED 阳极经限流电阻接 VCC，阴极接 IO。输出低电平时 LED 亮。

```c
#include <reg52.h>
sbit LED = P1^0;
void main(void) {
    while (1) { LED = 0; }
}
```

限流电阻按 `(VCC - Vf) / If` 估算。把数字代进去算一遍：

```text
VCC = 5 V，红色 LED 正向压降 Vf ≈ 2 V，希望电流 If = 5 mA
R = (5 - 2) / 0.005 = 600 Ω
实际取 510 Ω → If ≈ 5.9 mA；取 1 kΩ → If ≈ 3 mA
```

两个值都能点亮，差别只是亮度。**不要为了亮而取到 100 Ω**：那时电流 30 mA，已经超过单个 IO 的持续能力，轻则 IO 口电压被拉高导致逻辑电平不对，重则烧端口。

不同颜色的 Vf 差别不小，算的时候别套用红色的 2 V：

| 颜色 | 典型 Vf | 5V 下取 1 kΩ 的电流 |
| --- | --- | --- |
| 红 / 黄 | 1.8 ~ 2.2 V | 约 3 mA |
| 绿 | 2.0 ~ 2.4 V | 约 2.7 mA |
| 蓝 / 白 | 2.8 ~ 3.4 V | 约 1.8 mA |

所以同一块板子上红绿蓝用同样的电阻，看起来亮度会明显不一样——这不是 LED 坏了。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：软件消抖的两段确认流程，核心是「变化后等一会儿再读」">
<text class="ts" x="380" y="24" text-anchor="middle">按键不是数字信号，是有抖动的机械触点</text>
<rect class="b1" x="30" y="60" width="160" height="50" rx="9"/>
<rect class="b2" x="225" y="60" width="150" height="50" rx="9"/>
<rect class="b3" x="410" y="60" width="150" height="50" rx="9"/>
<rect class="b5" x="595" y="60" width="135" height="50" rx="9"/>
<line class="l" x1="190" y1="85" x2="225" y2="85" marker-end="url(#arr)"/>
<line class="l" x1="375" y1="85" x2="410" y2="85" marker-end="url(#arr)"/>
<line class="l" x1="560" y1="85" x2="595" y2="85" marker-end="url(#arr)"/>
<text class="ts" x="110" y="76" text-anchor="middle" dominant-baseline="middle">按键按下</text>
<text class="ts" x="110" y="95" text-anchor="middle" dominant-baseline="middle">电平抖动 5~20ms</text>
<text class="ts" x="300" y="76" text-anchor="middle" dominant-baseline="middle">延时 15ms</text>
<text class="ts" x="300" y="95" text-anchor="middle" dominant-baseline="middle">第一次确认</text>
<text class="ts" x="485" y="76" text-anchor="middle" dominant-baseline="middle">再次读取</text>
<text class="ts" x="485" y="95" text-anchor="middle" dominant-baseline="middle">状态仍为按下</text>
<text class="ts" x="662" y="76" text-anchor="middle" dominant-baseline="middle">确认动作</text>
<text class="ts" x="662" y="95" text-anchor="middle" dominant-baseline="middle">只触发一次</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">输入前先写 1 · P0 需外接上拉 · 按下与松开都要消抖</text>
</svg>
<figcaption>图 1：软件消抖的两段确认流程，核心是「变化后等一会儿再读」</figcaption>
</figure>

## 二、准双向 IO 的特点

51 的 IO 读作输入前要先写 1，让它进入高阻输入状态。这是初学者常踩的坑：

```c
P1 = 0xFF;      // 先把 P1 全部置 1
if (P1_0 == 0) { /* 按键按下 */ }
```

P0 口没有内部上拉，做输入时必须外接上拉电阻，否则引脚悬空，读数随机。

<figure class="fig">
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
</figure>

「读之前先写 1」这条规矩，从结构图上一看就明白：锁存器里是 0 时，**强下拉管一直导通**，引脚被死死按在低电平上，外面无论接什么你读到的都是 0。只有写 1 让下拉管截止，引脚才由弱上拉抬到高电平，这时外部拉低才能被读出来。

同一张图也解释了另外两件事：

- **为什么灌电流远大于拉电流。** 下拉是一只导通阻抗很低的管子，能吸十几 mA；上拉只是个几十 kΩ 的弱电阻，输出高电平时只能提供几十 µA。所以 LED 接成「阳极接 VCC、阴极接 IO、写 0 点亮」才有足够电流。
- **为什么 P0 做输出也常要外接上拉。** P0 连弱上拉都没有（它要兼做地址总线），写 1 时引脚是高阻态而不是高电平，不接上拉就没法输出有效的高。

> [!CAUTION] 不要把两个 IO 直接对接
> 一个写 0、一个写 1 时，强下拉管直接对着弱上拉，虽然电流被上拉电阻限制住不至于烧，> 但电平是乱的。两块板子之间通信要共地，并且约定好谁是输出谁是输入。

## 三、按键消抖

机械触点抖动会产生多次高低变化。软件消抖最简单可靠：

- 检测到电平变化后延时 10～20 ms；
- 再读一次，仍为按下才确认；
- 松开时同理，避免一次按下触发多次动作。

> [!TIP] 别用长延时“等”
> `delay_ms(20)` 在简单项目里够用，但会阻塞其他任务。多任务场景应改成定时扫描，见 [裸机架构与状态机](#/rtos/baremetal)。

**非阻塞的写法**是在定时器中断里每 10 ms 采一次样，主循环只看结果：

```c
volatile uint8_t key_state;      // 已消抖的稳定状态
void timer0_isr(void) interrupt 1 {
    static uint8_t last, cnt;
    uint8_t now = KEY_PIN;       // 每 10 ms 进来一次
    if (now != last) { last = now; cnt = 0; }
    else if (cnt < 2) {          // 连续 2 次相同才认
        if (++cnt == 2) key_state = now;
    }
}
```

「连续 2 次相同」意味着抖动要持续超过 20 ms 才会被误认，而机械抖动一般在 5~20 ms，所以这个阈值够用。想更稳就把次数加到 3，代价是按键响应慢 10 ms——**消抖本质上就是在「响应快」和「不误触发」之间选一个延迟**。

硬件消抖是另一条路：按键并联一个 0.1 µF 电容，配合 10 kΩ 上拉，时间常数 τ = 10k × 0.1µ = 1 ms，再串一级施密特触发器整形。它不占 CPU，但每个按键都要加元件，按键多了成本和板面都划不来。所以**少量关键按键用硬件，矩阵键盘一律用软件**。

## 四、矩阵键盘怎么扫

4×4 键盘用 4 行输出、4 列输入。逐行拉低，读列线，哪列为低就定位到交叉点。

扫描频率 100 Hz 左右就够；太快会浪费 CPU，太慢手感迟钝。扫描时同样要消抖。

矩阵键盘有一个纯软件解决不了的问题叫**鬼键（ghosting）**。当同时按下三个键、而它们恰好构成一个矩形的三个角时，电流会绕着走：第 1 行拉低 → 经按键 A 到第 1 列 → 经按键 B 回到第 2 行 → 经按键 C 到第 2 列，于是你会读到第四个角上「有键按下」，但那里根本没人按。

| 方案 | 做法 | 代价 |
| --- | --- | --- |
| 忽略 | 只支持单键，检测到多键就全部丢弃 | 最简单，够用于大多数场合 |
| 二极管隔离 | 每个按键串一只二极管挡住回流 | 每键多一个元件，支持全键无冲 |
| 限制组合 | 把需要同时按的键排在同一行 | 布局受限 |

普通设备选第一种就行；只有键盘、游戏手柄这类需要多键同按的才上二极管。

> [!TIP] 扫描时列线要有确定电平
> 行输出用 51 的准双向口时，非选中行要写 1（高阻），否则多行同时为 0，整个矩阵都是糊的。> 列输入则必须有上拉，没按键时读到 1——P0 做列线时别忘了外接上拉。

## 例子：按键按一次 LED 翻转一次

```c
#include <reg52.h>
sbit LED = P1^0;
sbit KEY = P1^4;              // 按键接 P1.4，按下为低

void delay_ms(unsigned int n) {
    unsigned int i;
    while (n--) for (i = 0; i < 110; i++);
}

void main(void) {
    P1 = 0xFF;                // 准双向 IO：先写 1 才能读输入
    while (1) {
        if (KEY == 0) {
            delay_ms(20);     // 抖动等待
            if (KEY == 0) {   // 二次确认
                LED = ~LED;
                while (KEY == 0);   // 等松开，避免连触发
            }
        }
    }
}
```

这个版本简单但会阻塞。把它改成定时扫描版，就是 [裸机架构与状态机](#/rtos/baremetal) 的练习。

## 深化：拉电流与灌电流

- 51 的低电平灌电流能力通常强于高电平拉电流，LED 优先接成低电平点亮。
- 单个 IO 电流有限，驱动继电器、蜂鸣器必须加三极管或驱动芯片。
- 长线连接时串一个小电阻并加施密特触发，边沿才可靠。

> [!TIP] LED 亮度不对先看接法
> 同样是限流电阻，高电平驱动与低电平驱动的实际电流可能差很多。

## 进阶：灌电流极限与端口锁存

51 的 IO 灌电流能力有限：单个引脚常见 10～20 mA，整个端口有总量限制。点亮 8 个 LED 时，每个 5 mA 就可能接近端口上限，表现为亮度随点亮数量变化。

对策：用锁存器（74HC573）或驱动芯片（ULN2003）分担电流，MCU 只给控制信号。

另一个进阶点是**读—改—写竞争**：`P1 |= 0x01;` 在中断中也可能被打断，因为 8051 的读改写不是原子的。中断与主循环同时操作同一端口时，应改为影子变量：

```c
static unsigned char p1_shadow = 0xFF;
p1_shadow |= 0x01;
P1 = p1_shadow;
```

## 常见坑

1. P0 口当输入不加上拉电阻
2. 读 IO 前没先写 1
3. 按键不消抖导致一次按下触发多次
4. 用 IO 直接驱动继电器
5. 限流电阻过小导致 IO 过载

## 自测题

> [!QUESTION] 51 的 P0 口做输入为什么要外接上拉？
> P0 是开漏结构，没有内部上拉；悬空时电平不确定，必须外接上拉电阻。

> [!QUESTION] 准双向 IO 读输入前要做什么？
> 先向该口写 1，使输出管截止、引脚进入输入状态，然后再读。

> [!QUESTION] 按键为什么要消抖？
> 机械触点闭合与断开会抖动 5～20 ms，不处理会被识别成多次按下；可延时后二次确认。

> [!QUESTION] 为什么 LED 常接成低电平点亮？
> 51 的灌电流能力通常强于拉电流，低电平点亮能获得更可靠的亮度。
