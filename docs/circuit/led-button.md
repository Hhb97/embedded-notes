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

<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：RC 加施密特把抖动的按键沿整形成一次干净跳变">
<text class="th" x="380" y="30" text-anchor="middle">RC 把抖动抹平，施密特把沿整干净</text>
<text class="ts" x="40" y="76" dominant-baseline="middle">原始</text>
<line class="l" x1="140" y1="56" x2="220" y2="56"/>
<line class="l" x1="220" y1="56" x2="220" y2="96"/>
<line class="l" x1="220" y1="96" x2="236" y2="96"/>
<line class="l" x1="236" y1="96" x2="236" y2="56"/>
<line class="l" x1="236" y1="56" x2="248" y2="56"/>
<line class="l" x1="248" y1="56" x2="248" y2="96"/>
<line class="l" x1="248" y1="96" x2="262" y2="96"/>
<line class="l" x1="262" y1="96" x2="262" y2="56"/>
<line class="l" x1="262" y1="56" x2="272" y2="56"/>
<line class="l" x1="272" y1="56" x2="272" y2="96"/>
<line class="l" x1="272" y1="96" x2="660" y2="96"/>
<text class="ts" x="246" y="44" text-anchor="middle">抖动 5~20 ms</text>
<text class="ts" x="40" y="156" dominant-baseline="middle">RC 后</text>
<line class="ld" x1="140" y1="148" x2="650" y2="148"/>
<text class="ts" x="658" y="148" dominant-baseline="middle">VIH</text>
<line class="ld" x1="140" y1="164" x2="650" y2="164"/>
<text class="ts" x="658" y="164" dominant-baseline="middle">VIL</text>
<line class="l" x1="140" y1="136" x2="220" y2="136"/>
<line class="l" x1="220" y1="136" x2="300" y2="168"/>
<line class="l" x1="300" y1="168" x2="400" y2="176"/>
<line class="l" x1="400" y1="176" x2="660" y2="176"/>
<text class="ts" x="40" y="236" dominant-baseline="middle">整形后</text>
<line class="l" x1="140" y1="216" x2="330" y2="216"/>
<line class="l" x1="330" y1="216" x2="330" y2="256"/>
<line class="l" x1="330" y1="256" x2="660" y2="256"/>
<text class="ta" x="420" y="238" dominant-baseline="middle">只翻一次</text>
<line class="ld" x1="330" y1="128" x2="330" y2="266"/>
<rect class="bg" x="40" y="272" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="290" text-anchor="middle" dominant-baseline="middle">RC 把快速抖动平均掉，施密特的回差保证输出只翻一次</text>
<text class="ts" x="380" y="308" text-anchor="middle" dominant-baseline="middle">τ 要盖住抖动时长，但别大到让按键摸起来迟钝——1~10 ms 是常用区间</text>
</svg>
<figcaption>图 2：同一次按键的三个阶段。RC 负责把毛刺压下去，回差负责让沿只翻一次</figcaption>
</figure>

看中间那条曲线就明白 RC 在干什么：它把抖动期间的快速跳变**平均**成一条缓慢变化的斜坡。但斜坡本身带来一个新问题——电压会在逻辑门的阈值附近停留很久，普通 CMOS 输入在这段时间里会反复翻转，甚至因为两只管子同时导通而发热。

所以 RC 后面要接**施密特触发器**。它有回差（上升沿按 VIH 判、下降沿按 VIL 判），电压进入阈值区后不会来回跳，输出只干净地翻一次。51 的普通 IO 不是施密特输入，所以纯 RC 消抖在 51 上效果有限；STM32 的 GPIO 输入带施密特，情况好得多。

取值上有个现实的权衡：

| τ = RC | 滤波效果 | 手感 |
| --- | --- | --- |
| 0.1 ms | 基本没用，抖动照样穿过去 | 跟手 |
| 1 ms | 滤掉毛刺，长抖动仍需软件补 | 跟手 |
| 10 ms | 大部分抖动被吃掉 | 略有延迟，可接受 |
| 100 ms | 彻底干净 | 明显迟钝，像卡了一下 |

**1~10 ms 配合软件二次确认**是性价比最高的组合：硬件负责把毛刺压到软件采样周期以下，软件负责最终判定。想只靠硬件做到彻底干净，代价一定是手感变差。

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

## 进阶：按键的 ESD 与漏电流

机械按键在干燥环境下会积累静电，直接打到 MCU 引脚。进阶做法：

- 串联 100 Ω～1 kΩ 电阻限制 ESD 电流；
- 引脚到 GND 加 TVS 或肖特基二极管；
- 上拉电阻改小（如 4.7 kΩ）能提高抗干扰，代价是按下时电流增大。

高阻抗输入还要考虑**漏电流**：某些 MCU 输入漏电流可达 1 μA，配合 1 MΩ 上拉会产生 1 V 压降，导致高电平不够高。上拉电阻一般不要超过 100 kΩ。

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
