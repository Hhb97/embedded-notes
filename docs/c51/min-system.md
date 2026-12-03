---
level: 基础
tags: [51, 最小系统, 晶振, 复位, 时序]
summary: 51 最小系统的三件套：电源、晶振、复位。讲清机器周期与指令周期，以及为什么「能烧进去」不等于「能跑起来」。
---

# 51 最小系统与时序

> [!ABSTRACT] 一句话版本
> - 最小系统 = 电源 + 晶振 + 复位 + 芯片；少任何一项都可能表现为「程序没运行」。
> - 51 的一个机器周期等于 12 个时钟周期（经典 12T 内核），延时与定时器都据此计算。
> - EA 引脚决定从内部还是外部取程序，接错会导致程序死活跑不起来。

## 一、先画最小系统

经典 8051 最小系统只需要：

- **电源**：VCC 接 5V（或对应电平），GND 接地，VCC 与 GND 之间放 0.1uF 去耦电容。
- **晶振**：晶振接 XTAL1 / XTAL2，两个 20pF 左右电容接地；也可用有源晶振直接输入时钟。
- **复位**：RST 引脚接电容到 VCC、电阻到 GND，上电瞬间产生高电平复位。
- **EA**：使用内部程序存储器时接高电平；接低电平会从外部存储器取指。

> [!WARNING] 先量电源再写代码
> 超过一半的「程序不跑」是电源、复位或晶振问题。上电后先量 VCC，再看 RST 是否回到低电平。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：51 最小系统四件套，先确认电源和复位再怀疑程序">
<text class="ts" x="380" y="24" text-anchor="middle">能烧进去 ≠ 能跑起来</text>
<rect class="b1" x="30" y="70" width="150" height="48" rx="9"/>
<rect class="b2" x="215" y="70" width="150" height="48" rx="9"/>
<rect class="b3" x="400" y="70" width="150" height="48" rx="9"/>
<rect class="b5" x="585" y="70" width="145" height="48" rx="9"/>
<line class="l" x1="180" y1="94" x2="215" y2="94" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="94" x2="400" y2="94" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="94" x2="585" y2="94" marker-end="url(#arr)"/>
<text class="ts" x="105" y="85" text-anchor="middle" dominant-baseline="middle">电源 5V</text>
<text class="ts" x="105" y="104" text-anchor="middle" dominant-baseline="middle">去耦 0.1uF</text>
<text class="ts" x="290" y="85" text-anchor="middle" dominant-baseline="middle">晶振</text>
<text class="ts" x="290" y="104" text-anchor="middle" dominant-baseline="middle">XTAL1 / XTAL2</text>
<text class="ts" x="475" y="85" text-anchor="middle" dominant-baseline="middle">复位电路</text>
<text class="ts" x="475" y="104" text-anchor="middle" dominant-baseline="middle">RST 上电复位</text>
<text class="ts" x="657" y="85" text-anchor="middle" dominant-baseline="middle">8051</text>
<text class="ts" x="657" y="104" text-anchor="middle" dominant-baseline="middle">EA 接高电平</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">12 MHz 晶振 → 机器周期 1 us（经典 12T 内核）</text>
</svg>
<figcaption>图 1：51 最小系统四件套，先确认电源和复位再怀疑程序</figcaption>
</figure>

## 二、时钟与时序

经典 51 内核把晶振频率 12 分频作为机器周期。12 MHz 晶振下：

- 时钟周期 = 1/12 MHz ≈ 83.3 ns；
- 机器周期 = 12 × 83.3 ns = 1 us；
- 多数指令需要 1～2 个机器周期。

所以老代码里 `for(i=0;i<110;i++);` 常用来粗略延时 1 ms——它依赖编译器与优化等级，**只能用于粗略等待**，精确时序必须用定时器。

## 三、复位后发生了什么

复位把 PC 清零、IO 口恢复为高电平、部分寄存器回到默认值。程序从 `0000H` 开始执行。

如果复位电路时间常数太小，晶振还没起振就结束复位，程序会从不确定状态开始——表现是「有时能跑，有时不能」。

## 四、烧录不成功先查什么

- 串口下载：检查 TX/RX 是否交叉接、共地、电平匹配（51 多为 5V TTL，不能直连 RS232）。
- 并口/专用编程器：检查芯片型号与供电。
- STC 系列冷启动下载：先点下载再上电，是它的正常流程，不是故障。

## 例子：晶振不起振怎么量

现象：程序烧录成功，LED 不闪，串口无输出。

```text
1. 万用表量 VCC：应为 5 V（或芯片要求值）
2. 示波器看 XTAL1：应有约 11.0592 MHz 波形，幅值接近 VCC 的一半以上
3. 看 RST：上电瞬间为高，约 100 ms 后回到低
4. 量 EA：应为高电平
```

若 XTAL 无波形，先查两颗 20 pF 负载电容是否焊反或虚焊；若波形幅度很小，可能是晶振负载电容不匹配。先排除硬件，再怀疑代码。

## 深化：12T 与 1T 不是一回事

- 传统 8051 是 12T，一个机器周期 12 个时钟；STC 一些新型号是 1T，速度差一个数量级。
- 延时循环和软件时序必须按具体芯片的时钟结构重算。
- 定时器初值也要按对应内核计算，不能照搬旧例程。

> [!TIP] 先确认内核类型
> 同样 12 MHz，12T 与 1T 的定时器溢出时间差 12 倍。

## 进阶：起振裕量与晶振选型

晶振能否可靠起振取决于反相放大器的增益裕量、负载电容与等效串联电阻（ESR）。

- 负载电容偏大：起振慢，甚至不起振；偏小：频率偏高，对串口波特率不利。
- 20 pF 只是起点；换晶振后要用频率计实测，必要时微调到 15～22 pF。
- 长引线或面包板会增加杂散电容，量产板与调试板可能需要不同负载电容。

更隐蔽的问题是**电源上升斜率**：某些 51 在 VCC 上升过慢时复位电路先释放，晶振还没稳定。解决办法是加大复位电容，或用专用复位芯片（如 MAX810）给出确定的复位阈值与延时。

## 常见坑

1. 没接 EA 或 EA 接错电平
2. 电源没加去耦电容
3. 复位时间太短
4. TX/RX 接反或没共地
5. 把软件延时当精确时钟用

## 自测题

> [!QUESTION] 51 最小系统包含哪些部分？
> 电源与去耦、晶振与负载电容、复位电路、芯片与 EA 配置；缺一项都可能表现为程序不运行。

> [!QUESTION] 12 MHz 经典 12T 51 的机器周期是多少？
> 12 个时钟周期，即 1 us；定时器初值和软件延时都基于这个基准。

> [!QUESTION] 为什么程序「有时能跑有时不能」要怀疑复位电路？
> 复位时间太短时晶振尚未稳定，程序从不确定状态开始；上电表现随机。

> [!QUESTION] 串口下载失败最先查什么？
> TX/RX 是否交叉、是否共地、电平是否匹配；STC 冷启动下载还需先点下载再上电。
