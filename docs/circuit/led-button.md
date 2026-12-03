---
level: 基础
tags: [LED, 按键, 上拉电阻, 限流电阻, 消抖]
summary: LED 限流电阻与按键上拉/下拉的完整计算，含低电平驱动、灌电流和 RC 消抖两张实例电路。
---

# LED 与按键：两个最常用电路

> [!ABSTRACT] 一句话版本
> - 51 的灌电流能力通常强于拉电流，LED 优先接成 IO 低电平点亮。
> - 按键必须有一个明确电平：上拉电阻让未按下为高，按下接地为低。
> - 硬件消抖用 RC，软件消抖用两次确认；两者可以叠加但不要互相依赖。

## 一、LED 电路怎么算

51 的 P1 口输出低电平时能灌入电流，所以典型接法是：VCC → 限流电阻 → LED → IO。

限流电阻公式：`R = (VCC - Vf) / I`。5 V 电源、红色 LED 压降约 2 V，取 8 mA：

```text
R = (5 - 2) / 0.008 = 375 Ω  → 取 330 Ω 或 390 Ω
I = 3 / 330 ≈ 9.1 mA
```

<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 1：左边 LED 低电平点亮，右边按键上拉加 RC 消抖">
<line class="c-w" x1="120" y1="48" x2="120" y2="32"/>
<text class="c-val" x="120" y="28" text-anchor="middle">P1.0</text>
<line class="c-w" x1="120" y1="48" x2="120" y2="60"/>
<line class="c-w" x1="120" y1="94" x2="120" y2="106"/>
<path class="c-sym" d="M 114 60 L 126 64.2 L 114 68.5 L 126 72.8 L 114 77 L 126 81.2 L 114 85.5 L 126 89.8 L 114 94"/>
<text class="c-val" x="154" y="77" text-anchor="start">R1 330 Ω</text>
<line class="c-w" x1="120" y1="106" x2="120" y2="124"/>
<path class="c-sym" d="M 110 124 L 130 124 L 120 138 Z"/>
<line class="c-w" x1="108" y1="140" x2="132" y2="140"/>
<line class="c-w" x1="120" y1="140" x2="120" y2="166"/>
<line class="c-w" x1="134" y1="122" x2="146" y2="112"/>
<line class="c-w" x1="139" y1="122" x2="151" y2="112"/>
<text class="c-val" x="154" y="130" text-anchor="start">LED</text>
<line class="c-w" x1="120" y1="166" x2="120" y2="178"/>
<line class="c-w" x1="109" y1="178" x2="131" y2="178"/>
<line class="c-w" x1="113" y1="183" x2="127" y2="183"/>
<line class="c-w" x1="117" y1="188" x2="123" y2="188"/>
<text class="c-val" x="240" y="72" text-anchor="middle">低电平点亮</text>
<text class="c-val" x="240" y="104" text-anchor="middle">I ≈ 9 mA</text>
<line class="c-w" x1="520" y1="48" x2="520" y2="32"/>
<text class="c-val" x="520" y="28" text-anchor="middle">VCC 5V</text>
<line class="c-w" x1="520" y1="48" x2="520" y2="60"/>
<line class="c-w" x1="520" y1="94" x2="520" y2="106"/>
<path class="c-sym" d="M 514 60 L 526 64.2 L 514 68.5 L 526 72.8 L 514 77 L 526 81.2 L 514 85.5 L 526 89.8 L 514 94"/>
<text class="c-val" x="554" y="77" text-anchor="start">R2 10 kΩ</text>
<line class="c-w" x1="430" y1="128" x2="440" y2="128"/>
<line class="c-w" x1="600" y1="128" x2="610" y2="128"/>
<circle class="c-dot" cx="440" cy="128" r="3.2"/>
<circle class="c-dot" cx="600" cy="128" r="3.2"/>
<line class="c-w" x1="440" y1="128" x2="592" y2="114"/>
<line class="c-w" x1="520" y1="106" x2="520" y2="128"/>
<line class="c-w" x1="650" y1="128" x2="650" y2="147"/>
<line class="c-w" x1="650" y1="159" x2="650" y2="178"/>
<line class="c-w" x1="638" y1="147" x2="662" y2="147"/>
<line class="c-w" x1="638" y1="159" x2="662" y2="159"/>
<text class="c-val" x="676" y="153" text-anchor="start">C1 100 nF</text>
<line class="c-w" x1="610" y1="128" x2="650" y2="128"/>
<line class="c-w" x1="650" y1="178" x2="650" y2="190"/>
<line class="c-w" x1="639" y1="190" x2="661" y2="190"/>
<line class="c-w" x1="643" y1="195" x2="657" y2="195"/>
<line class="c-w" x1="647" y1="200" x2="653" y2="200"/>
<line class="c-w" x1="520" y1="128" x2="400" y2="128"/>
<text class="c-val" x="520" y="158" text-anchor="middle">KEY</text>
<text class="ts" x="520" y="205" text-anchor="middle">未按下为高，按下为低；C1 硬件消抖</text>
</svg>
<figcaption>图 1：左边 LED 低电平点亮，右边按键上拉加 RC 消抖</figcaption>
</figure>

> [!NOTE] 为什么不是 IO 直接驱动
> IO 输出能力有限，且高电平拉电流通常弱于低电平灌电流。继电器、蜂鸣器一律加驱动管。

## 二、按键为什么要上拉

未按下时，如果引脚什么都不接，电平是悬空的，读数随机。上拉 10 kΩ 到 VCC 后：

- 未按下：引脚被拉到高电平；
- 按下：引脚接地，读到低电平；
- 电流只有 5 V / 10 kΩ = 0.5 mA，功耗可忽略。

下拉电阻则相反：未按下为低，按下接 VCC 为高。选哪种取决于你的逻辑习惯。

## 三、RC 消抖的时间常数

图 1 中 R2=10 kΩ、C1=100 nF，时间常数 `τ = RC = 1 ms`。按键抖动通常 5～20 ms，所以实际工程中：

- RC 负责滤掉几毫秒内的毛刺；
- 软件再做 10～20 ms 二次确认。

电容太大按下边沿会变慢，太小滤波效果不足；1～10 ms 是常用区间。

## 四、实例：把 LED 换成蜂鸣器

蜂鸣器工作电流常达 20～30 mA，接近或超过 IO 能力。做法是把 LED 换成「电阻 + NPN 三极管」：

IO → 1 kΩ → 三极管基极；三极管集电极接蜂鸣器负极，蜂鸣器正极接 VCC，发射极接地。

基极电流约 `(5-0.7)/1k ≈ 4.3 mA`，按 hFE=50 估算可驱动约 200 mA，足够。

## 例子：3.3 V 场景怎么改参数

如果 MCU 是 3.3 V，LED 蓝灯压降约 3.0 V，目标 2 mA：

```text
R = (3.3 - 3.0) / 0.002 = 150 Ω
P = I²R = 0.000004 × 150 = 0.6 mW
```

按键上拉改为 3.3 V 时，10 kΩ 的低电平电流为 `3.3/10k = 0.33 mA`，仍可忽略。

注意：蓝/白 LED 的压降高于红灯，照搬红色的 330 Ω 会明显偏暗。

## 深化：灌电流与拉电流不对称

- 51 低电平灌电流通常强于高电平拉电流，LED 接低边驱动更稳。
-  Ports 在复位瞬间状态不确定，LED 可能短暂闪一下；这不代表程序出错。
- 按键上拉电阻取 4.7～10 kΩ 都常见；太小浪费电流，太大易受干扰。

> [!TIP] 先量引脚电平再改代码
> 按键“有时没反应”时，先用万用表量未按下与按下时的引脚电压。

## 常见坑

1. LED 不串限流电阻
2. 按键输入悬空不加上拉/下拉
3. 上拉电阻取 100 Ω 造成无谓耗电
4. RC 消抖电容取得过大导致边沿过缓
5. 蜂鸣器直接由 IO 驱动

## 自测题


> [!QUESTION] 5 V 电源、红色 LED 压降 2 V，取 8 mA 时限流电阻约多少？
> 约 375 Ω，工程上取 330 Ω 或 390 Ω；对应电流约 9 mA 或 7.7 mA。

> [!QUESTION] 按键为什么必须上拉或下拉？
> 否则未按下时引脚悬空、读数随机；上拉使未按下为高、按下接地为低。

> [!QUESTION] 10 kΩ 与 100 nF 的 RC 时间常数是多少？
> τ = RC = 1 ms；实际还要配合软件 10～20 ms 二次确认来消抖。

> [!QUESTION] 为什么蜂鸣器要用三极管驱动？
> 蜂鸣器电流常达 20～30 mA，超过或接近 IO 能力；用三极管放大电流并隔离 IO。
