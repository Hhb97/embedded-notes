---
level: 基础
tags: [数码管, 矩阵键盘, I2C, SPI, 74HC595]
summary: 数码管动态扫描、矩阵键盘行列扫描，以及用 IO 软件模拟 I2C/SPI 的基本思路。
---

# 数码管、矩阵键盘与总线

> [!ABSTRACT] 一句话版本
> - 数码管靠**动态扫描**省 IO：逐位点亮，利用视觉暂留形成“同时亮”。
> - 矩阵键盘用行列交叉定位按键；扫描与消抖要一起做。
> - 51 没有硬件 I2C/SPI 时，用普通 IO 模拟时序即可，关键是严格按手册的电平与边沿。

## 一、数码管动态扫描

共阴极数码管：段线给高电平点亮，位选给低电平选中。每轮只点亮一位，延时 1～2 ms 后切下一位。

- 扫描频率太低会闪烁；一般整屏刷新 50～100 Hz。
- 段线串限流电阻，位选电流较大时加三极管或驱动芯片。
- 切换位选前先关段线，避免“鬼影”。

<figure class="fig">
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
</figure>

鬼影的成因就是上图第二行：位选已经切到第 2 位了，段线上还留着第 1 位的数据，于是第 2 位在那一小段时间里显示了不属于它的内容。时间虽短，但肉眼能看出来——表现为暗淡的重影，而不是明显的错字。

正确顺序是四步，缺一不可：

```c
SEG = 0x00;          // ① 关段（先灭）
BIT_SEL = bit_tab[i]; // ② 切位选
SEG = seg_tab[buf[i]];// ③ 送新段数据
// ④ 保持 1~2 ms，下一轮再从 ① 开始
```

刷新率怎么定：整屏至少 50 Hz 才不闪，8 位数码管就是每秒扫 8×50 = 400 次，每位分到 1 / 400 = 2.5 ms。想更稳可以提到 100 Hz，每位 1.25 ms。**低于 50 Hz 肉眼就能看出闪烁**，尤其是余光扫过或者用手机拍的时候。

> [!TIP] 亮度不够别靠延长点亮时间
> 动态扫描下每位只亮 1/8 的时间，平均亮度天然只有静态的 1/8。> 想更亮要加大瞬时电流（减小限流电阻）并确认位选管能承受，而不是拉长每位的点亮时间——> 那会直接把刷新率拉低到闪烁。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：数码管动态扫描的节奏，刷新太慢会闪、切换不关段会有鬼影">
<text class="ts" x="380" y="24" text-anchor="middle">省 IO 的代价是需要持续扫描</text>
<rect class="b1" x="30" y="65" width="160" height="50" rx="9"/>
<rect class="b2" x="225" y="65" width="150" height="50" rx="9"/>
<rect class="b3" x="410" y="65" width="150" height="50" rx="9"/>
<rect class="b5" x="595" y="65" width="135" height="50" rx="9"/>
<line class="l" x1="190" y1="90" x2="225" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="375" y1="90" x2="410" y2="90" marker-end="url(#arr)"/>
<line class="l" x1="560" y1="90" x2="595" y2="90" marker-end="url(#arr)"/>
<text class="ts" x="110" y="81" text-anchor="middle" dominant-baseline="middle">逐位扫描</text>
<text class="ts" x="110" y="100" text-anchor="middle" dominant-baseline="middle">位选 + 段选</text>
<text class="ts" x="300" y="81" text-anchor="middle" dominant-baseline="middle">1~2ms/位</text>
<text class="ts" x="300" y="100" text-anchor="middle" dominant-baseline="middle">视觉暂留</text>
<text class="ts" x="485" y="81" text-anchor="middle" dominant-baseline="middle">整屏刷新</text>
<text class="ts" x="485" y="100" text-anchor="middle" dominant-baseline="middle">50~100 Hz</text>
<text class="ts" x="662" y="81" text-anchor="middle" dominant-baseline="middle">关段再换位</text>
<text class="ts" x="662" y="100" text-anchor="middle" dominant-baseline="middle">消除鬼影</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">I2C 看边沿与应答 · SPI 看 CPOL/CPHA 与 CS</text>
</svg>
<figcaption>图 1：数码管动态扫描的节奏，刷新太慢会闪、切换不关段会有鬼影</figcaption>
</figure>

## 二、矩阵键盘

4 行输出、4 列输入：逐行拉低，读列线。某列为低说明交叉点按键被按下。

扫描周期 10 ms 左右；按键状态做两次确认，避免把抖动识别成多次按键。

## 三、软件模拟 I2C

I2C 只有两根线：SCL（时钟）与 SDA（数据）。主机控制时钟，数据在 SCL 高电平期间保持稳定，在 SCL 低电平时改变。

关键时序：起始条件（SCL 高时 SDA 由高变低）、停止条件（SCL 高时 SDA 由低变高）、应答位（第 9 个时钟由从机拉低 SDA）。

> [!TIP] 先写“按位发字节”
> 把 `i2c_write_byte()` 与 `i2c_read_byte()` 写对，再谈寄存器读写；逻辑分析仪是验证时序最快的办法。

## 四、软件模拟 SPI

SPI 有四根线：SCK、MOSI、MISO、CS。主机产生时钟，在上升沿或下降沿采样，由 CPOL/CPHA 决定模式。

与 I2C 相比，SPI 没有地址概念，靠 CS 选中从机；速度更快，但线更多，也没有内置应答机制。

两者怎么选，看这张表：

| 维度 | I2C | SPI |
| --- | --- | --- |
| 线数 | 2 根（SCL/SDA） | 4 根 + 每个从机一根 CS |
| 寻址 | 7 位地址，总线上找 | 靠 CS 片选 |
| 速度 | 100 k / 400 k 常见 | 几 MHz 到几十 MHz |
| 应答 | 有 ACK，能知道对方在不在 | 无，发出去就不管了 |
| 上拉 | 必须外接（开漏） | 不需要 |
| 适合 | 传感器、EEPROM，慢速少量数据 | 屏幕、Flash，大批量数据 |

一句话概括：**线少、要知道对方在不在、速度不高 → I2C；要快、数据量大 → SPI。**

软件模拟时还有一个实际差别：I2C 要在每个字节后读 ACK，所以 SDA 要在输入输出之间来回切换；SPI 的 MOSI 和 MISO 是分开的两根线，方向固定，代码反而更简单。**第一次写软件模拟总线，建议先从 SPI 入手。**

> [!TIP] CPOL / CPHA 记不住就看两件事
> CPOL 决定**空闲时 SCK 是高还是低**，CPHA 决定**在第一个边沿还是第二个边沿采样**。> 四种组合里最常用的是模式 0（空闲低、第一个上升沿采样）。接错了现象很典型：> 数据整体错位一位，或者读回来全是 0x00 / 0xFF。

## 例子：数码管显示 1234

共阴极、位选低有效，四位数码管逐位扫描：

```c
code unsigned char seg[] = {0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07,0x7F,0x6F};
unsigned char digits[4] = {1,2,3,4};

void scan(void) {
    unsigned char i;
    for (i = 0; i < 4; i++) {
        P2 = 0xFF;             // 先关位选，避免鬼影
        P0 = seg[digits[i]];   // 段码
        P2 = ~(1 << i);        // 选中第 i 位
        delay_ms(2);
    }
}
```

每轮约 8 ms，整屏刷新率约 125 Hz，肉眼不会闪。若看到某位特别亮或暗，查该位的位选驱动能力。

## 深化：扫描是后台任务

- 动态扫描必须由定时中断或高频主循环保证，不能被长延时打断。
- I2C 总线空闲时 SCL/SDA 都应为高，需要上拉电阻；线长时降低速率。
- SPI 从机 CS 必须由主机控制，多个从机不能同时选中。

> [!TIP] 先量时序再改代码
> 软件模拟总线出问题时，逻辑分析仪一眼就能看出是起始条件、应答还是时钟极性错了。

## 进阶：I2C 时钟拉伸与总线仲裁

I2C 从机可以通过**时钟拉伸**把 SCL 拉低，迫使主机等待。软件模拟 I2C 时必须在每个时钟高电平后读回 SCL，确认它真的变高再继续，否则会在从机未准备好时写数据。

多主机场景中还要处理仲裁：两个主机同时发起始条件时，谁先输出低电平谁胜出；输的一方必须立即转为从机模式。

SPI 的进阶点是**模式 3 的采样边沿**与 NSS 行为。某些从机要求 CS 在最后一个时钟后保持一段时间（th），在逻辑分析仪上看起来是“波形对了但数据错”，实际是片选释放太早。

## 常见坑

1. 数码管刷新太慢导致闪烁
2. 切换位选前没关段线造成鬼影
3. I2C 没有上拉电阻
4. SPI 模式与从机不匹配
5. 按键扫描与显示扫描互相阻塞

## 自测题

> [!QUESTION] 数码管为什么要动态扫描？
> 为了减少 IO 占用，逐位点亮并利用视觉暂留；整屏刷新通常保持 50～100 Hz 才不闪。

> [!QUESTION] 动态扫描出现鬼影怎么处理？
> 切换位选前先关闭段线，确认位选稳定后再送新段码。

> [!QUESTION] I2C 起始条件是什么？
> SCL 为高时 SDA 由高变低；停止条件则是 SCL 为高时 SDA 由低变高。

> [!QUESTION] SPI 与 I2C 的主要区别是什么？
> SPI 靠 CS 选从机、四线制、无应答、速度更快；I2C 两线制、按地址寻址、有应答、速率较低。
