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

限流电阻按 `(VCC - Vf) / If` 估算：5V 电源、红色 LED 压降约 2V、期望 5 mA，则约 600 Ω，取 510 Ω 或 1 kΩ 都能亮。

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

## 三、按键消抖

机械触点抖动会产生多次高低变化。软件消抖最简单可靠：

- 检测到电平变化后延时 10～20 ms；
- 再读一次，仍为按下才确认；
- 松开时同理，避免一次按下触发多次动作。

> [!TIP] 别用长延时“等”
> `delay_ms(20)` 在简单项目里够用，但会阻塞其他任务。多任务场景应改成定时扫描，见 [裸机架构与状态机](#/rtos/baremetal)。

## 四、矩阵键盘怎么扫

4×4 键盘用 4 行输出、4 列输入。逐行拉低，读列线，哪列为低就定位到交叉点。

扫描频率 100 Hz 左右就够；太快会浪费 CPU，太慢手感迟钝。扫描时同样要消抖。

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
