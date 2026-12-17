---
level: 进阶
tags: [51, 红外, NEC, 外部中断, 定时器, 状态机]
summary: 红外遥控的载波与接收头、NEC 帧与位时序、用 INT0 加 Timer0 测下降沿间隔并解码的状态机、重复码与长按，并与 RC5、Sony 对比。
---

# 红外遥控与 NEC 协议解码

> [!ABSTRACT] 一句话版本
> - 遥控器把 38 kHz 载波按「有 / 无」调制成脉冲串；接收头解调后输出低有效的数字波形，MCU 只需量下降沿之间的时间。
> - NEC 用「脉冲距离」编码：下降沿间隔 1.125 ms 是 0，2.25 ms 是 1，前导 13.5 ms，重复码 11.25 ms。
> - 51 上用 INT0 下降沿中断 + Timer0 计机器周期，配时间窗判决，状态机收满 32 位后校验两对反码。思路与具体芯片无关。

## 一、红外遥控的硬件：载波与接收头

遥控器里是一颗红外 LED（常见波长 940 nm），MCU 用 38 kHz 方波驱动它，再按协议把载波「开 / 关」成一段段**脉冲串（burst）**。38 kHz 的周期是 1 / 38 kHz ≈ 26.3 µs，NEC 的 562.5 µs 脉冲约含 21 个载波周期。

为什么不直接亮灭 LED？环境光（阳光、白炽灯）基本是直流或几十 Hz 的闪动，离 38 kHz 很远。接收头（VS1838B、HS0038 这一类）内部集成了光电二极管、放大与 AGC、38 kHz 带通和解调检波，只放行载波频带内的信号，外部几乎不用加元件，3 个引脚（OUT、GND、VCC，引脚顺序因型号而异，**以所用器件数据手册为准**）。

> [!NOTE] 输出极性
> 典型接收头平时输出高电平，收到载波时输出低电平，即「有载波 = 低」，所以 MCU 看到的波形是遥控器脉冲串的反相。这是常见做法，**极性与最短脉冲宽度要求以所用模块数据手册为准**。电源脚旁放去耦电容，电源纹波会让接收头误输出。

## 二、NEC 帧：前导、32 位数据、末尾脉冲

<figure class="fig">
<svg viewBox="0 0 760 304" class="dg" role="img" aria-label="图 1：NEC 一帧的接收头输出波形与重复码">
<text class="ts" x="30" y="24" text-anchor="start">接收头输出：高 = 无载波，低 = 有载波（比例：10 px = 1 ms）</text>
<line class="l" x1="14" y1="70" x2="30" y2="70"/>
<line class="l" x1="30" y1="70" x2="30" y2="110"/>
<line class="l" x1="30" y1="110" x2="120" y2="110"/>
<line class="l" x1="120" y1="110" x2="120" y2="70"/>
<line class="l" x1="120" y1="70" x2="165" y2="70"/>
<rect class="b1" x="165" y="62" width="270" height="56" rx="4"/>
<text class="ts" x="300" y="82" text-anchor="middle" dominant-baseline="middle">地址 8 位 + 地址反码 8 位</text>
<text class="ts" x="300" y="100" text-anchor="middle" dominant-baseline="middle">每位 1.125 或 2.25 ms</text>
<rect class="b3" x="435" y="62" width="270" height="56" rx="4"/>
<text class="ts" x="570" y="82" text-anchor="middle" dominant-baseline="middle">命令 8 位 + 命令反码 8 位</text>
<text class="ts" x="570" y="100" text-anchor="middle" dominant-baseline="middle">低位先发</text>
<line class="l" x1="705" y1="70" x2="705" y2="110"/>
<line class="l" x1="705" y1="110" x2="711" y2="110"/>
<line class="l" x1="711" y1="110" x2="711" y2="70"/>
<line class="l" x1="711" y1="70" x2="745" y2="70"/>
<text class="ts" x="75" y="50" text-anchor="middle">前导脉冲</text>
<text class="ts" x="745" y="50" text-anchor="end">末尾脉冲 562.5 µs</text>
<line class="l" x1="30" y1="140" x2="120" y2="140" marker-end="url(#arr)"/>
<line class="l" x1="120" y1="140" x2="30" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="75" y="158" text-anchor="middle">9 ms 低</text>
<line class="l" x1="120" y1="140" x2="165" y2="140" marker-end="url(#arr)"/>
<line class="l" x1="165" y1="140" x2="120" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="146" y="176" text-anchor="middle">4.5 ms 高</text>
<line class="l" x1="165" y1="140" x2="435" y2="140" marker-end="url(#arr)"/>
<line class="l" x1="435" y1="140" x2="165" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="300" y="158" text-anchor="middle">8 个 0 + 8 个 1 = 27 ms</text>
<line class="l" x1="435" y1="140" x2="705" y2="140" marker-end="url(#arr)"/>
<line class="l" x1="705" y1="140" x2="435" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="570" y="158" text-anchor="middle">8 个 0 + 8 个 1 = 27 ms</text>
<line class="la" x1="30" y1="200" x2="705" y2="200" marker-end="url(#arr-a)"/>
<line class="la" x1="705" y1="200" x2="30" y2="200" marker-end="url(#arr-a)"/>
<text class="ta" x="367" y="218" text-anchor="middle">标准 NEC 一帧：13.5 + 27 + 27 = 67.5 ms（另加末尾脉冲）</text>
<text class="ts" x="30" y="248" text-anchor="start">重复码：按住不放时，从上一帧起点算每 108 ms 发一次</text>
<line class="l" x1="14" y1="266" x2="30" y2="266"/>
<line class="l" x1="30" y1="266" x2="30" y2="286"/>
<line class="l" x1="30" y1="286" x2="120" y2="286"/>
<line class="l" x1="120" y1="286" x2="120" y2="266"/>
<line class="l" x1="120" y1="266" x2="142" y2="266"/>
<line class="l" x1="142" y1="266" x2="142" y2="286"/>
<line class="l" x1="142" y1="286" x2="148" y2="286"/>
<line class="l" x1="148" y1="286" x2="148" y2="266"/>
<line class="l" x1="148" y1="266" x2="200" y2="266"/>
<text class="ts" x="215" y="276" text-anchor="start" dominant-baseline="middle">9 ms 低 + 2.25 ms 高 + 562.5 µs 低，两个下降沿相距 11.25 ms</text>
</svg>
<figcaption>图 1：一帧由前导、32 位数据和末尾脉冲组成；因为每对「字节 + 反码」恰有 8 个 0 和 8 个 1，标准帧长是固定的</figcaption>
</figure>

数据顺序：**地址、地址反码、命令、命令反码，每个字节低位在先（LSB first）**。反码让接收端能自检，也使帧长固定：一个字节与它的反码合起来永远是 8 个 0 + 8 个 1，即 8 × 1.125 + 8 × 2.25 = 27 ms，两对共 54 ms，加前导 13.5 ms 得 67.5 ms。

**扩展 NEC** 取消地址反码，改用 16 位地址（地址低字节、高字节），命令部分不变；此时帧长随数据变化，地址校验也就没有了，只能校验命令那一对。用哪一种要靠抓波形或看设备资料确认。

## 三、位编码与时间窗

<figure class="fig">
<svg viewBox="0 0 760 224" class="dg" role="img" aria-label="图 2：NEC 逻辑 0 与逻辑 1 的脉冲距离编码与下降沿间隔">
<line class="l" x1="20" y1="80" x2="40" y2="80"/>
<line class="l" x1="40" y1="80" x2="40" y2="120"/>
<line class="l" x1="40" y1="120" x2="96" y2="120"/>
<line class="l" x1="96" y1="120" x2="96" y2="80"/>
<line class="l" x1="96" y1="80" x2="152" y2="80"/>
<line class="l" x1="152" y1="80" x2="152" y2="120"/>
<line class="l" x1="152" y1="120" x2="208" y2="120"/>
<line class="l" x1="208" y1="120" x2="208" y2="80"/>
<line class="l" x1="208" y1="80" x2="377" y2="80"/>
<line class="l" x1="377" y1="80" x2="377" y2="120"/>
<line class="l" x1="377" y1="120" x2="433" y2="120"/>
<line class="l" x1="433" y1="120" x2="433" y2="80"/>
<line class="l" x1="433" y1="80" x2="455" y2="80"/>
<line class="ld" x1="40" y1="56" x2="40" y2="160"/>
<line class="ld" x1="152" y1="56" x2="152" y2="160"/>
<line class="ld" x1="377" y1="56" x2="377" y2="160"/>
<text class="ts" x="40" y="46" text-anchor="middle">下降沿 ①</text>
<text class="ts" x="152" y="46" text-anchor="middle">下降沿 ②</text>
<text class="ts" x="377" y="46" text-anchor="middle">下降沿 ③</text>
<text class="tb" x="124" y="100" text-anchor="middle" dominant-baseline="middle">位 0</text>
<text class="tb" x="292" y="100" text-anchor="middle" dominant-baseline="middle">位 1</text>
<text class="ts" x="124" y="68" text-anchor="middle">562.5 µs</text>
<text class="ts" x="292" y="68" text-anchor="middle">1.6875 ms</text>
<text class="ts" x="68" y="136" text-anchor="middle">562.5 µs</text>
<text class="ts" x="180" y="136" text-anchor="middle">562.5 µs</text>
<text class="ts" x="405" y="136" text-anchor="middle">562.5 µs</text>
<line class="la" x1="40" y1="172" x2="152" y2="172" marker-end="url(#arr-a)"/>
<line class="la" x1="152" y1="172" x2="40" y2="172" marker-end="url(#arr-a)"/>
<line class="la" x1="152" y1="172" x2="377" y2="172" marker-end="url(#arr-a)"/>
<line class="la" x1="377" y1="172" x2="152" y2="172" marker-end="url(#arr-a)"/>
<text class="ta" x="96" y="190" text-anchor="middle">1.125 ms</text>
<text class="ts" x="96" y="208" text-anchor="middle">≈ 1037 周期 → 0</text>
<text class="ta" x="264" y="190" text-anchor="middle">2.25 ms</text>
<text class="ts" x="264" y="208" text-anchor="middle">≈ 2074 周期 → 1</text>
<rect class="bg" x="476" y="40" width="264" height="150" rx="8"/>
<text class="tb" x="488" y="60" text-anchor="start">NEC 位编码（脉冲距离）</text>
<text class="ts" x="488" y="86" text-anchor="start">逻辑 0：562.5 µs 低 + 562.5 µs 高</text>
<text class="ts" x="488" y="106" text-anchor="start">逻辑 1：562.5 µs 低 + 1.6875 ms 高</text>
<text class="ts" x="488" y="132" text-anchor="start">低 = 载波存在（接收头输出 LOW）</text>
<text class="ts" x="488" y="152" text-anchor="start">判决只看相邻下降沿的间隔</text>
<text class="ts" x="488" y="172" text-anchor="start">总长 1.125 ms / 2.25 ms</text>
</svg>
<figcaption>图 2：两个位的脉冲宽度相同，区别只在后面的高电平有多长，所以量「下降沿到下降沿」就够了</figcaption>
</figure>

晶振 11.0592 MHz、12T 的标准 51，机器周期 = 12 / 11.0592 MHz ≈ 1.085 µs，Timer0 / Timer1 每个机器周期加 1。把各时间换成计数值：

```text
1.125 ms ÷ 1.085 µs ≈ 1037    2.25 ms ÷ 1.085 µs ≈ 2074    13.5 ms ÷ 1.085 µs ≈ 12442
16 位计数最多数 65536 个周期 ≈ 71.1 ms，量最长的前导（13.5 ms）绰绰有余
```

遥控器的振荡器有误差，所以判决用**时间窗**而不是精确值：

| 间隔 | 标称 | 判决窗口 | 机器周期窗口 |
| --- | --- | --- | --- |
| 位 0 | 1.125 ms | 0.9～1.4 ms | 829～1290 |
| 位 1 | 2.25 ms | 1.9～2.6 ms | 1751～2396 |
| 重复码 | 11.25 ms | 10～12.5 ms | 9216～11519 |
| 前导 | 13.5 ms | 12.5～15 ms | 11520～13824 |

窗口互不重叠，12.5 ms（11520 周期）是重复码与前导之间的分界。若换成 12 MHz 晶振（1 µs / 周期），或 STC 等 1T 单片机（机器周期 = 1 个时钟，以所用器件手册为准），窗口数字都要重算。

## 四、8051 解码：INT0 + Timer0 + 状态机

接线：接收头 OUT 接 P3.2（INT0），配成**下降沿触发**（`IT0 = 1`）；Timer0 工作在 16 位定时（方式 1）、不停地数机器周期。每来一个下降沿进中断：读出并清零计数值，这个值就是「与上一个下降沿的间隔」。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 3：NEC 解码状态机：空闲、等前导、收数据位、完成">
<rect class="b" x="30" y="90" width="110" height="50" rx="9"/>
<text class="tb" x="85" y="107" text-anchor="middle" dominant-baseline="middle">IDLE</text>
<text class="ts" x="85" y="126" text-anchor="middle" dominant-baseline="middle">空闲</text>
<rect class="b3" x="230" y="90" width="110" height="50" rx="9"/>
<text class="tb" x="285" y="107" text-anchor="middle" dominant-baseline="middle">LEADER</text>
<text class="ts" x="285" y="126" text-anchor="middle" dominant-baseline="middle">等前导</text>
<rect class="b1" x="430" y="90" width="110" height="50" rx="9"/>
<text class="tb" x="485" y="107" text-anchor="middle" dominant-baseline="middle">DATA</text>
<text class="ts" x="485" y="126" text-anchor="middle" dominant-baseline="middle">收 32 位</text>
<rect class="b2" x="630" y="90" width="110" height="50" rx="9"/>
<text class="tb" x="685" y="107" text-anchor="middle" dominant-baseline="middle">DONE</text>
<text class="ts" x="685" y="126" text-anchor="middle" dominant-baseline="middle">帧完成</text>
<line class="l" x1="140" y1="115" x2="230" y2="115" marker-end="url(#arr)"/>
<text class="ts" x="185" y="104" text-anchor="middle">首个下降沿</text>
<line class="l" x1="340" y1="115" x2="430" y2="115" marker-end="url(#arr)"/>
<text class="ts" x="385" y="104" text-anchor="middle">12.5～15 ms</text>
<line class="l" x1="540" y1="115" x2="630" y2="115" marker-end="url(#arr)"/>
<text class="ts" x="585" y="104" text-anchor="middle">收满 32 位</text>
<line class="ld" x1="260" y1="90" x2="260" y2="36"/>
<line class="ld" x1="260" y1="36" x2="70" y2="36"/>
<line class="ld" x1="70" y1="36" x2="70" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="165" y="26" text-anchor="middle">重复码 10～12.5 ms → rep = 1</text>
<line class="ld" x1="460" y1="90" x2="460" y2="62"/>
<line class="ld" x1="460" y1="62" x2="310" y2="62"/>
<line class="ld" x1="310" y1="62" x2="310" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="385" y="52" text-anchor="middle">超窗：当前沿作新起点</text>
<line class="l" x1="685" y1="140" x2="685" y2="188"/>
<line class="l" x1="685" y1="188" x2="85" y2="188"/>
<line class="l" x1="85" y1="188" x2="85" y2="140" marker-end="url(#arr)"/>
<text class="ts" x="385" y="178" text-anchor="middle">主程序校验两对反码，通过则键值有效，回 IDLE</text>
<rect class="bg" x="30" y="208" width="700" height="30" rx="8"/>
<text class="ts" x="380" y="223" text-anchor="middle" dominant-baseline="middle">任意状态：Timer0 溢出（约 71 ms 无下降沿）→ 回 IDLE</text>
</svg>
<figcaption>图 3：状态机只有三个活动状态；窗口外的间隔不报错，而是把当前下降沿当作新帧的起点，这样不会因为一个毛刺丢掉真正的帧</figcaption>
</figure>

下面是 Keil C51 风格的概念代码（**简化示意**，省略了主程序和消抖 / 长按处理）：

```c
#include <reg52.h>
unsigned char data d[4];             // 地址、地址反码、命令、命令反码
unsigned char data st, n;            // st: 0 空闲 1 等前导 2 收数据位；n: 已收位数
bit done, rep;                       // 整帧收完 / 收到重复码，主程序取走后清零
#define IN(t, lo, hi) ((t) >= (lo) && (t) <= (hi))   // 窗口单位：机器周期

void int0_isr(void) interrupt 0 {    // IT0 = 1，下降沿触发
    unsigned int t;
    TR0 = 0;  t = ((unsigned int)TH0 << 8) | TL0;    // 与上一个下降沿的间隔
    TH0 = 0;  TL0 = 0;  TR0 = 1;                     // 重新计时
    if (st == 2) {
        if (IN(t, 829, 1290))       d[n >> 3] >>= 1;                       // 位 0
        else if (IN(t, 1751, 2396)) { d[n >> 3] >>= 1; d[n >> 3] |= 0x80; } // 位 1
        else { st = 1; return; }                     // 超窗
        if (++n == 32) { st = 0; done = 1; }
    } else if (st == 1) {
        if (IN(t, 11520, 13824))     { st = 2; n = 0; }     // 前导
        else if (IN(t, 9216, 11519)) { rep = 1; st = 0; }   // 重复码
    } else st = 1;                                   // 空闲：第一个下降沿
}
void t0_isr(void) interrupt 1 { TF0 = 0; st = 0; }   // 约 71 ms 没有边沿：回空闲
void ir_init(void) {
    TMOD = (TMOD & 0xF0) | 0x01;     // Timer0 方式 1
    IT0 = 1; PX0 = 1;                // 下降沿触发；INT0 设高优先级
    ET0 = 1; EX0 = 1; TR0 = 1; EA = 1;
}
```

位按「低位先到」逐个右移进当前字节（`>>= 1`，新位放进最高位），每满 8 位刚好把该字节还原；`n >> 3` 选字节。主程序里：`if (done) { done = 0; if ((d[0] ^ d[1]) == 0xFF && (d[2] ^ d[3]) == 0xFF) key = d[2]; }`，并要及时拷走，下一帧起码 40 ms 后才会覆盖 `d[]`。

## 五、与其他红外协议对比

| 协议 | 载波 | 位编码 | 帧 |
| --- | --- | --- | --- |
| NEC | 38 kHz | 脉冲距离：0 = 562.5 µs + 562.5 µs，1 = 562.5 µs + 1.6875 ms | 前导 9 + 4.5 ms，32 位，低位先发 |
| RC5 | 36 kHz | 曼彻斯特（双相），每位 1.778 ms | 14 位（含起始与翻转位），详见规范 |
| Sony SIRC | 40 kHz | 脉冲宽度：1 = 1.2 ms 脉冲，0 = 0.6 ms 脉冲，位间隔 0.6 ms | 起始 2.4 ms 脉冲；12 / 15 / 20 位三种，其余细节见规范 |

NEC 最适合「只量下降沿间隔」。RC5 的信息在每位中间的跳变方向里，Sony 的信息在脉冲宽度里，都要同时捕获上升沿和下降沿（只列公认数字，细节**以各协议规范为准**）。

## 例子：解码地址 0x00、命令 0x45

构造 32 位序列：地址 0x00 = 0000 0000；地址反码 0xFF；命令 0x45 = 0100 0101，低位先发为 1 0 1 0 0 0 1 0；命令反码 0xBA = 1011 1010，低位先发为 0 1 0 1 1 1 0 1。

| 字节 | 值 | 低位先发的位序 | 下降沿间隔（ms） |
| --- | --- | --- | --- |
| 地址 | 0x00 | 0 0 0 0 0 0 0 0 | 1.125 × 8 |
| 地址反码 | 0xFF | 1 1 1 1 1 1 1 1 | 2.25 × 8 |
| 命令 | 0x45 | 1 0 1 0 0 0 1 0 | 2.25, 1.125, 2.25, 1.125, 1.125, 1.125, 2.25, 1.125 |
| 命令反码 | 0xBA | 0 1 0 1 1 1 0 1 | 1.125, 2.25, 1.125, 2.25, 2.25, 2.25, 1.125, 2.25 |

示波器 / 逻辑分析仪抓到的间隔序列（机器周期，11.0592 MHz）：先是前导 `12442`（13.5 ms），接着地址 8 个 `≈1037`，反码 8 个 `≈2074`，然后命令 `2074, 1037, 2074, 1037, 1037, 1037, 2074, 1037`……共 33 个间隔，总和 13.5 + 27 + 27 = 67.5 ms。

解码：前 8 位都落在位 0 窗口，`d[0]` 右移 8 次得 0x00；接着 8 个位 1，`d[1]` = 0xFF；命令字节依次移入 1,0,1,0,0,0,1,0，每次新位放最高位，8 次后得 0x45；`d[3]` = 0xBA。校验：`0x00 ^ 0xFF = 0xFF`，`0x45 ^ 0xBA = 0xFF`，两对都通过，键值 = 0x45。

## 深化：为什么量下降沿到下降沿，以及中断延迟预算

位 0 与位 1 的低电平一样宽（562.5 µs），区别在后面的高电平，所以要量整个周期，或上升沿也捕获。接收头还会让输出脉宽相对原始脉冲变宽或变窄（幅度与信号强度、距离有关，以数据手册为准）；但每个脉冲的下降沿延迟几乎一致，所以**下降沿到下降沿**的间隔基本不受影响，比测脉宽稳。

延迟预算：INT0 响应本身只要几个机器周期（约几 µs），窗口宽度却有 ±200～350 µs（0 窗口 −225～+275 µs，1 窗口 ±350 µs）。真正的风险是其他中断占住 CPU：数码管动态扫描、串口、毫秒节拍的 ISR 若超过 100～200 µs，读到的计数值就会偏大。办法是把 INT0 设为高优先级，其他 ISR 尽量短（见 [定时器与中断](#/c51/timer-irq)、[中断服务程序设计](#/rtos/isr-design)）。

## 进阶：重复码、长按与移植

- **按下与长按**：首帧到来 = 按下事件。按住期间，上一帧起点之后 108 ms 起每 108 ms 来一个重复码。应用层常见做法：首帧动作一次，忽略前几个重复码（如 5 个，约 0.5 s），之后每个重复码动作一次，实现「长按连发」；用 1 ms 节拍计时，超过约 150 ms（略大于 108 ms）没有帧也没有重复码，就判定松手。
- **去抖动与去伪**：红外没有触点抖动，但有干扰毛刺：窗口判决丢弃异常间隔，反码校验挡住误码；要更稳可要求同一键值连收两次才确认，代价是多等约 108 ms。
- **移植**：思路是「时间戳 + 间隔窗口」，换到 STM32 可用输入捕获测量下降沿时间戳（见 [定时器：PWM 与输入捕获](#/stm32/timer)），窗口数字按定时器计数频率重算；换成 1T 的 51 同理。

## 常见坑

1. 把「低电平 = 有载波」理解反，或把 INT0 配成低电平触发（`IT0 = 0`），一个脉冲期间反复进中断。
2. 前导取 12～15 ms、重复码取 10～12.5 ms，两窗在 12～12.5 ms 重叠，边界处被误判；窗口要不相交。
3. 没有 Timer0 溢出超时，收到半帧后状态卡在 DATA，下一帧整体错位。
4. 晶振换成 12 MHz 或用 1T 单片机，窗口常数没重算。
5. ISR 里读 `TH0 / TL0` 没先停定时器，低字节进位时会读到错的高字节，间隔偏差约 256 周期。
6. 主程序读 `d[]` 太晚、或没有校验反码就使用键值；接收头电源没去耦、日光灯下频繁误触发。

## 自测题

> [!QUESTION] 11.0592 MHz、12T 的 51，NEC 的 2.25 ms 间隔对应多少机器周期？
> 机器周期 = 12 / 11.0592 MHz ≈ 1.085 µs，2250 µs ÷ 1.085 µs ≈ 2074；同理 1.125 ms ≈ 1037，前导 13.5 ms ≈ 12442。

> [!QUESTION] 为什么测相邻下降沿的间隔，而不是测低电平的宽度？
> 位 0 与位 1 的低电平都是 562.5 µs，区别在后面的高电平长度，要测整个位周期。接收头会使脉宽变宽或变窄，但两个下降沿的延迟基本相同，间隔不受影响。

> [!QUESTION] 重复码与前导怎么区分？
> 前导 9 ms + 4.5 ms = 13.5 ms，重复码 9 ms + 2.25 ms = 11.25 ms，都是下降沿到下降沿的间隔；窗口取 12.5～15 ms（11520～13824 周期）与 10～12.5 ms（9216～11519 周期），在 12.5 ms 处分界。

> [!QUESTION] 命令 0x45 的反码是多少？低位先发时两个字节各是什么位序？
> 反码 0xBA（0x45 + 0xBA = 0xFF）。0x45 = 0100 0101，低位先发为 1 0 1 0 0 0 1 0；0xBA = 1011 1010，低位先发为 0 1 0 1 1 1 0 1。

> [!QUESTION] 标准 NEC 帧为什么长度固定？总长是多少？
> 每个字节与它的反码合起来恰有 8 个 0 和 8 个 1，即 8 × 1.125 + 8 × 2.25 = 27 ms；两对 54 ms 加前导 13.5 ms 为 67.5 ms（末尾脉冲 562.5 µs 另算）。扩展 NEC 没有地址反码，长度会变化。
