---
level: 进阶
tags: [传感器, 上拉电阻, RC滤波, 电平转换, 保护]
summary: 传感器接口的四个实用电路：开漏上拉、RC 低通、电阻分压电平转换与输入保护。
---

# 传感器接口与保护电路

> [!ABSTRACT] 一句话版本
> - 开漏/开集输出的传感器必须外接上拉，否则永远读不到高电平。
> - RC 低通放在 ADC 输入端，能滤掉毛刺并给采样电容提供低阻源。
> - 电平转换与保护决定接口在现场环境下能不能长期稳定。

## 一、开漏输出与上拉

很多传感器（I2C 器件、报警输出、霍尔开关）采用开漏输出：只能主动拉低，高电平靠上拉。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 1：开漏传感器上拉后经 RC 低通进入 ADC">
<text class="ts" x="380" y="22" text-anchor="middle">上拉负责电平，RC 负责信号质量</text>
<line class="c-w" x1="120" y1="48" x2="120" y2="32"/>
<text class="c-val" x="120" y="28" text-anchor="middle">VCC 3V3</text>
<line class="c-w" x1="120" y1="48" x2="120" y2="60"/>
<line class="c-w" x1="120" y1="88" x2="120" y2="100"/>
<path class="c-sym" d="M 114 60 L 126 63.5 L 114 67 L 126 70.5 L 114 74 L 126 77.5 L 114 81 L 126 84.5 L 114 88"/>
<text class="c-val" x="154" y="74" text-anchor="start">Rp 4.7 kΩ</text>
<line class="c-w" x1="120" y1="100" x2="120" y2="130"/>
<rect class="c-ic" x="84" y="130" width="72" height="56" rx="7"/>
<text class="c-title" x="120" y="152" text-anchor="middle">传感器</text>
<text class="c-val" x="120" y="172" text-anchor="middle">开漏输出</text>
<line class="c-w" x1="120" y1="186" x2="120" y2="198"/>
<line class="c-w" x1="109" y1="198" x2="131" y2="198"/>
<line class="c-w" x1="113" y1="203" x2="127" y2="203"/>
<line class="c-w" x1="117" y1="208" x2="123" y2="208"/>
<line class="c-w" x1="120" y1="100" x2="300" y2="100"/>
<line class="c-w" x1="300" y1="100" x2="312" y2="100"/>
<line class="c-w" x1="408" y1="100" x2="420" y2="100"/>
<path class="c-sym" d="M 312 94 L 324 106 L 336 94 L 348 106 L 360 94 L 372 106 L 384 94 L 396 106 L 408 94"/>
<text class="c-val" x="360" y="86" text-anchor="middle">R 1 kΩ</text>
<line class="c-w" x1="460" y1="100" x2="460" y2="124"/>
<line class="c-w" x1="460" y1="136" x2="460" y2="160"/>
<line class="c-w" x1="448" y1="124" x2="472" y2="124"/>
<line class="c-w" x1="448" y1="136" x2="472" y2="136"/>
<text class="c-val" x="486" y="130" text-anchor="start">C 100 nF</text>
<line class="c-w" x1="420" y1="100" x2="460" y2="100"/>
<line class="c-w" x1="460" y1="160" x2="460" y2="172"/>
<line class="c-w" x1="449" y1="172" x2="471" y2="172"/>
<line class="c-w" x1="453" y1="177" x2="467" y2="177"/>
<line class="c-w" x1="457" y1="182" x2="463" y2="182"/>
<line class="c-w" x1="460" y1="100" x2="620" y2="100"/>
<rect class="c-ic" x="600" y="130" width="100" height="56" rx="8"/>
<text class="c-title" x="650" y="152" text-anchor="middle">MCU ADC</text>
<line class="c-w" x1="580" y1="174" x2="600" y2="174"/>
<text class="c-val" x="608" y="178" text-anchor="start">IN</text>
<line class="c-w" x1="620" y1="100" x2="620" y2="130"/>
<text class="ts" x="250" y="210" text-anchor="middle">上拉 + RC 低通：既保证高电平，又滤掉毛刺</text>
</svg>
<figcaption>图 1：开漏传感器上拉后经 RC 低通进入 ADC</figcaption>
</figure>

上拉电阻取值：

```text
Rp 太小 → 电流大、功耗高，且从机拉低困难
Rp 太大 → 上升沿慢，高速通信时读取错误
I2C 100 kHz 常用 4.7 kΩ，400 kHz 常用 2.2 kΩ
```

## 二、RC 低通截止频率

图 1 中 R=1 kΩ、C=100 nF：

```text
fc = 1 / (2πRC) ≈ 1.6 kHz
```

传感器是慢变化量（温度、光照）时，1 kHz 左右的带宽足够；若是振动等高频信号，就要减小 C。

> [!TIP] RC 还有第二个作用
> ADC 采样瞬间需要从信号源快速充电。电容提供瞬时电荷，相当于降低了源阻抗。

## 三、电平转换实例

5 V 传感器接到 3.3 V MCU 的 ADC：用两个电阻分压。

```text
5 V → R1 2 kΩ → 节点 → R2 3.3 kΩ → GND
节点电压 = 5 × 3.3 / (2 + 3.3) ≈ 3.11 V  （安全）
```

若传感器输出是数字信号，改用 MOS 电平转换电路；分压只适合模拟量或低速信号。

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：三种电平转换方案的适用范围对比">
<text class="th" x="380" y="30" text-anchor="middle">三种电平转换，先问方向和速度</text>
<rect class="b1" x="36" y="56" width="224" height="170" rx="9"/>
<text class="tb" x="148" y="82" text-anchor="middle" dominant-baseline="middle">电阻分压</text>
<text class="ts" x="148" y="114" text-anchor="middle" dominant-baseline="middle">两个电阻分压</text>
<text class="ts" x="148" y="142" text-anchor="middle" dominant-baseline="middle">方向：单向 5V→3.3V</text>
<text class="ts" x="148" y="170" text-anchor="middle" dominant-baseline="middle">速度：受 RC 限制，慢</text>
<text class="ts" x="148" y="198" text-anchor="middle" dominant-baseline="middle">场合：模拟量、低速</text>
<rect class="b2" x="282" y="56" width="224" height="170" rx="9"/>
<text class="tb" x="394" y="82" text-anchor="middle" dominant-baseline="middle">MOS 双向</text>
<text class="ts" x="394" y="114" text-anchor="middle" dominant-baseline="middle">一只 NMOS + 两端上拉</text>
<text class="ts" x="394" y="142" text-anchor="middle" dominant-baseline="middle">方向：双向自动</text>
<text class="ts" x="394" y="170" text-anchor="middle" dominant-baseline="middle">速度：几百 kHz</text>
<text class="ts" x="394" y="198" text-anchor="middle" dominant-baseline="middle">场合：I2C 这类开漏总线</text>
<rect class="b5" x="528" y="56" width="224" height="170" rx="9"/>
<text class="tb" x="640" y="82" text-anchor="middle" dominant-baseline="middle">专用转换芯片</text>
<text class="ts" x="640" y="114" text-anchor="middle" dominant-baseline="middle">电平转换 IC</text>
<text class="ts" x="640" y="142" text-anchor="middle" dominant-baseline="middle">方向：按型号定</text>
<text class="ts" x="640" y="170" text-anchor="middle" dominant-baseline="middle">速度：可到几十 MHz</text>
<text class="ts" x="640" y="198" text-anchor="middle" dominant-baseline="middle">场合：SPI、并行总线</text>
<rect class="bg" x="40" y="240" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="258" text-anchor="middle" dominant-baseline="middle">分压只适合模拟量和低速单向信号，用它接 SPI 时钟一定出问题</text>
<text class="ts" x="380" y="276" text-anchor="middle" dominant-baseline="middle">双向总线（I2C）只能用 MOS 方案或专用芯片，分压做不到双向</text>
</svg>
<figcaption>图 2：选哪种只看两件事——信号是单向还是双向，速度有多快</figcaption>
</figure>

分压为什么只能做低速：R1 和 R2 的并联电阻，加上后级输入电容和走线电容，构成一个低通。按上面的 2 kΩ 和 3.3 kΩ 算：

```text
R_并 = 2k ∥ 3.3k ≈ 1.24 kΩ
后级输入电容 + 走线电容按 20 pF 估
f_c = 1 / (2π × 1240 × 20p) ≈ 6.4 MHz
```
看起来够快？但要让方波边沿基本不变形，信号频率得比 f_c 低一个数量级以上，也就是**几百 kHz 以内**。拿它接 SPI 时钟（动辄几 MHz）就会发现波形变成了圆角三角，接收端采样全错。

双向总线（I2C）更是分压做不到的：SDA 两端都可能拉低，分压网络没有方向概念。这种场合只能用 **NMOS 双向电平转换**：一只 N 沟道 MOS，栅极接低压侧电源，源极接低压侧、漏极接高压侧，两边各自上拉。它利用 MOS 的体二极管实现双向，是 I2C 跨电平的标准做法。

> [!WARNING] 先查引脚是不是 5V 容忍
> 有些 3.3 V MCU 的部分引脚标了「5V tolerant」，可以直接接 5 V 信号，不用转换电路。> 但**模拟输入（ADC）和部分特殊功能引脚通常不容忍**，接上去会损坏。> 动手前先在数据手册的引脚表里确认这一列。

## 四、输入保护

现场接线可能接错、浪涌或带静电。最小保护：

- 串联 1 kΩ 电阻限制故障电流；
- 对电源与地各接一个肖特基钳位二极管；
- 长线加 TVS 管吸收浪涌。

GPIO 内部钳位二极管电流很小，不能替代外部保护。

## 例子：用 NTC 分压测温度

10 kΩ NTC 与 10 kΩ 固定电阻串联分压，接 3.3 V：

```text
Vout = 3.3 × 10k / (Rntc + 10k)
25 ℃ 时 Rntc = 10 kΩ → Vout = 1.65 V
```

12 位 ADC 读数约 `1.65 / 3.3 × 4095 ≈ 2048`。温度升高时 NTC 阻值下降，Vout 上升。用查表法把 ADC 值换成温度，比直接用 B 值公式在 MCU 上更省算力。

## 深化：上拉电阻也是功耗源

- 低电平时电流 = VCC / Rp；4.7 kΩ 在 3.3 V 下约 0.7 mA。
- 电池供电且传感器长期输出低电平时，要重新评估 Rp 或改用MOS 上拉。
- RC 低通的电容越大，信号延迟越明显；采样率与截止频率要匹配。

> [!TIP] 先量上升沿再调软件
> 通信不稳定时，用示波器看 SDA/SCL 上升沿是否过缓，比改协议参数有效。

## 进阶：输入阻抗与采样电容

ADC 前端的 RC 不只是滤波，还是给采样电容充电的电荷池。传感器输出阻抗高时，采样瞬间电压会下跌，读数偏低。

经验规则：信号源阻抗尽量低于 10 kΩ；更高阻抗要加电压跟随器，或延长采样时间。

若传感器与 MCU 电源不同域（例如传感器未上电而 MCU 已上电），信号可能通过 GPIO 的钳位二极管反灌，造成传感器“幽灵供电”。解决方法是串电阻限流，或用带关断功能的电平转换芯片。

## 常见坑

1. 开漏输出不接上拉
2. 上拉电阻接到 5 V 而 MCU 是 3.3 V
3. RC 电容过大导致响应迟钝
4. ADC 前不串电阻直接接长线
5. 依赖 GPIO 内部钳位做浪涌保护

## 自测题


> [!QUESTION] 开漏输出为什么必须上拉？
> 开漏只能主动拉低，高电平靠外部上拉电阻产生；没有上拉时引脚悬空。

> [!QUESTION] R=1 kΩ、C=100 nF 的 RC 截止频率约多少？
> fc = 1/(2πRC) ≈ 1.6 kHz，适合温度、光照等慢变化信号。

> [!QUESTION] 5 V 模拟信号接 3.3 V ADC 如何分压？
> 例如 R1=2 kΩ、R2=3.3 kΩ，节点约 3.11 V；同时串电阻限流保护。

> [!QUESTION] 为什么 GPIO 内部钳位二极管不能替代外部保护？
> 内部钳位二极管承受能力很弱，浪涌或错接时容易损坏；需要外部限流电阻、肖特基或 TVS。
