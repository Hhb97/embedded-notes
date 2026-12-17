---
level: 基础
tags: [51, 定时器, 中断, 溢出, 波特率]
summary: 51 定时器与中断：从预装初值到中断服务程序，讲清「为什么延时不能靠循环」以及中断里该做什么、不该做什么。
---

# 定时器与中断

> [!ABSTRACT] 一句话版本
> - 定时器的本质是计数器：每个机器周期加 1，溢出时置标志或触发中断。
> - 16 位定时器初值 = 65536 - 需要的计数次数；晶振与内核分频决定每次计数的时间。
> - 中断服务程序要短：置标志、读数据就退出，复杂处理放主循环。

## 一、定时器的两个模式

以模式 1（16 位定时）为例，12 MHz 经典 12T 内核每 1 us 加 1。要定时 1 ms，需要 1000 次计数：

```c
TH0 = (65536 - 1000) / 256;
TL0 = (65536 - 1000) % 256;
TR0 = 1;   // 启动定时器 0
```

查询方式下轮询 `TF0`；中断方式下使能 `ET0` 与 `EA`，溢出后自动跳到中断向量。

<figure class="fig">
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
</figure>

初值怎么算，把过程写全一遍就不会忘：

```text
目标：12 MHz 晶振、12T 内核，定时 1 ms
每个机器周期 = 12 / 12 MHz = 1 µs
1 ms 需要计数 1000 次
16 位定时器从初值加到 65536 溢出，所以初值 = 65536 − 1000 = 64536
TH0 = 64536 / 256 = 252 (0xFC)，TL0 = 64536 % 256 = 24 (0x18)
```

换晶振就要重算。11.0592 MHz 下机器周期是 1.085 µs，1 ms 只能计 921 次，初值变成 65536 − 921 = 64615——**这也是为什么别人的代码抄过来定时就不准**。

图上还有两件容易忽略的事。一是 **TF0 由硬件置位，但进中断后由硬件自动清零**，不用你管（这和串口的 RI/TI 不同，那两个必须软件清）。二是**从溢出到真正进 ISR 有延迟**：CPU 要先把当前指令执行完，再压栈跳转，这中间有 1~8 个机器周期的抖动。做微秒级时序时这个抖动不能忽略，做毫秒级 tick 则完全无所谓。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：定时器从计数到中断的完整链路，漏掉任一步都会「中断不进来」">
<text class="ts" x="380" y="24" text-anchor="middle">定时器是硬件计数器，中断是它的通知方式</text>
<rect class="b1" x="30" y="65" width="160" height="50" rx="9"/>
<rect class="b2" x="225" y="65" width="150" height="50" rx="9"/>
<rect class="b3" x="410" y="65" width="150" height="50" rx="9"/>
<rect class="b5" x="595" y="65" width="135" height="50" rx="9"/>
<line class="l" x1="190" y1="90" x2="225" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="375" y1="90" x2="410" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="560" y1="90" x2="595" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="110" y="81" text-anchor="middle" dominant-baseline="middle">计数器加 1</text>
<text class="ts" x="110" y="100" text-anchor="middle" dominant-baseline="middle">每个机器周期</text>
<text class="ts" x="300" y="81" text-anchor="middle" dominant-baseline="middle">溢出</text>
<text class="ts" x="300" y="100" text-anchor="middle" dominant-baseline="middle">TFx 置位</text>
<text class="ts" x="485" y="81" text-anchor="middle" dominant-baseline="middle">中断向量</text>
<text class="ts" x="485" y="100" text-anchor="middle" dominant-baseline="middle">跳转 ISR</text>
<text class="ts" x="662" y="81" text-anchor="middle" dominant-baseline="middle">清标志 / 重装</text>
<text class="ts" x="662" y="100" text-anchor="middle" dominant-baseline="middle">退出中断</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">初值 = 65536 - 计数次数 · 模式 1 必须手动重装</text>
</svg>
<figcaption>图 1：定时器从计数到中断的完整链路，漏掉任一步都会「中断不进来」</figcaption>
</figure>

## 二、中断系统

51 有 5 个基本中断源：外部中断 0/1、定时器 0/1、串口。中断向量固定在程序存储器的特定地址。

```c
void timer0_isr(void) interrupt 1 {
    TH0 = (65536 - 1000) / 256;
    TL0 = (65536 - 1000) % 256;
    tick_ms++;
}
```

> [!WARNING] 中断里重新装初值
> 模式 1 不会自动重装，漏装会导致第二次开始定时时长完全错误。模式 2（8 位自动重装）常用于波特率发生器。

漏装初值的现象很有特点：**第一次定时是准的，之后变成固定的 65.536 ms**（16 位从 0 数满）。所以「刚上电那一下正常，然后节奏就慢下来」基本就是这个原因。

两种模式的分工也值得记一下：

| 模式 | 位宽 | 重装 | 典型用途 |
| --- | --- | --- | --- |
| 模式 1 | 16 位 | 要软件重装 | 毫秒级 tick、长定时 |
| 模式 2 | 8 位 | 硬件自动重装 | 波特率发生器、固定短周期 |

波特率发生器必须用模式 2，原因就是**它不能有抖动**：串口每一位的宽度都靠它，要是每次都等中断去重装，那点延迟累积起来就会让后面几位采错。

## 三、中断里能做什么

判断标准只有一个：**这段代码会不会让 ISR 跑得比中断间隔还久**。1 ms 的 tick 中断，ISR 就不能占到 1 ms——否则下一次中断来的时候上一次还没结束，轻则丢中断，重则栈越压越深直接跑飞。

| 适合 | 不适合 |
| --- | --- |
| 置事件标志、累加计数器 | 长延时、复杂计算 |
| 读取并清空外设标志 | 调用不可重入函数 |
| 搬移少量固定长度数据 | 打印大量日志、动态内存分配 |

共享变量要加 `volatile`；多字节变量在 8 位机上被中断打断时可能读到「半新半旧」的值，需要关中断保护。

## 四、定时器还能做串口波特率

定时器 1 的模式 2 常作为串口波特率发生器。波特率与晶振、SMOD 位、初值相关：

`波特率 = 晶振 / (12 或 6) / (256 - 初值) / 32`（具体公式按芯片手册核对）。

这也解释了为什么串口通信对晶振精度敏感：波特率误差累积后，两边采样点会错开。

## 例子：用定时器做 1 ms 心跳

12 MHz 经典 12T 内核，机器周期 1 μs，定时 1 ms 需要 1000 次计数：

```c
unsigned int tick_ms;

void timer0_init(void) {
    TMOD |= 0x01;             // T0 模式 1：16 位定时
    TH0 = (65536 - 1000) / 256;
    TL0 = (65536 - 1000) % 256;
    ET0 = 1; EA = 1; TR0 = 1;
}

void t0_isr(void) interrupt 1 {
    TH0 = (65536 - 1000) / 256;   // 模式 1 必须重装
    TL0 = (65536 - 1000) % 256;
    tick_ms++;
}

void main(void) { timer0_init(); while (1); }
```

在主循环用 `if (tick_ms - last >= 500) { LED = ~LED; last = tick_ms; }` 就能得到 1 Hz 闪烁，且主循环不再被延时阻塞。

## 深化：中断与主循环的分工

- 中断负责「发生了什么」，主循环负责「怎么处理」；这样时序确定、逻辑清晰。
- 标志位用 volatile；主循环读取后清标志，避免在中断里做长任务。
- 中断嵌套要谨慎：资源竞争与栈开销都会上升。

> [!TIP] 短中断是纪律
> 中断服务程序越长，系统最坏响应时间越难估计。

## 进阶：定时器级联与捕获

单个 16 位定时器在 12 MHz 下最长定时约 65 ms。要做秒级时钟，不要靠软件累加溢出次数（误差会累积），而应：

- 用定时器 0 定时 1 ms 产生 tick，定时器 2 做自动重装长周期；
- 或用 T2 的捕获模式记录外部事件时间，两次捕获之差即周期，精度不受主循环影响。

中断嵌套也要算进最坏响应时间：若串口中断里关中断时间过长，定时器 tick 会丢失。经验法则是**任何中断里关中断不超过几个微秒**，长临界区必须拆分。

## 延伸阅读

- [中断服务程序设计：共享数据、临界区与竞态](#/rtos/isr-design)：volatile 不够用的原因、临界区与无锁方案
- [红外遥控与 NEC 协议解码](#/c51/ir-nec)：用外部中断 + 定时器解码 NEC

## 常见坑

1. 模式 1 溢出后忘记重装初值
2. 中断服务程序里做长延时
3. 共享变量没加 volatile
4. 多字节变量在中断与主循环间无保护
5. 波特率初值按错误的晶振频率计算

## 自测题

> [!QUESTION] 12 MHz 经典 12T 的 51，定时 1 ms 需要多少次计数？
> 1000 次；机器周期为 1 us，初值为 65536 - 1000。

> [!QUESTION] 模式 1 中断里为什么要重装 TH/TL？
> 模式 1 不会自动重装，溢出后计数器归零；不重装则下一次定时时长错误。

> [!QUESTION] 中断服务程序适合做什么？
> 置标志、累加计数、读取并清空外设标志、搬移少量数据；复杂计算和长延时应放到主循环。

> [!QUESTION] 为什么串口波特率对晶振敏感？
> 波特率由定时器初值和晶振频率算出；晶振误差会让采样点逐渐偏离，导致接收错误。
