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
