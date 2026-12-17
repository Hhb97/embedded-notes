---
level: 进阶
tags: [驱动电路, MOS管, 三极管, 继电器, 续流二极管, PID]
summary: 用 MOS 管驱动继电器与电机的低边开关电路：栅极电阻、下拉电阻与续流二极管的取值依据。
---

# 继电器与电机驱动电路

> [!ABSTRACT] 一句话版本
> - IO 不能直接驱动继电器或电机，必须用三极管/MOS 做低边开关。
> - 感性负载断电时会产生反向高压，必须加续流二极管吸收。
> - 栅极串小电阻抑制尖峰，栅极下拉保证关断状态明确。

## 一、低边开关电路

低边开关是指开关接在负载与 GND 之间：负载一端接 VCC，另一端接 MOS 漏极，源极接地。

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 1：NMOS 低边驱动继电器，D1 为续流二极管">
<text class="ts" x="380" y="22" text-anchor="middle">MCU 只负责给栅极一个小电流</text>
<text class="c-title" x="230" y="28" text-anchor="middle">Q1 NMOS</text>
<line class="c-w" x1="230" y1="52" x2="230" y2="76"/>
<line class="c-w" x1="180" y1="76" x2="192" y2="76"/>
<line class="c-w" x1="288" y1="76" x2="300" y2="76"/>
<path class="c-sym" d="M 192 70 L 204 82 L 216 70 L 228 82 L 240 70 L 252 82 L 264 70 L 276 82 L 288 70"/>
<text class="c-val" x="240" y="62" text-anchor="middle">R1 1 kΩ</text>
<line class="c-w" x1="300" y1="76" x2="380" y2="76"/>
<line class="c-w" x1="358" y1="130" x2="372" y2="130"/>
<line class="c-w" x1="372" y1="104" x2="372" y2="156"/>
<line class="c-w" x1="384" y1="104" x2="384" y2="156"/>
<line class="c-w" x1="384" y1="104" x2="402" y2="104"/>
<line class="c-w" x1="384" y1="156" x2="402" y2="156"/>
<text class="c-val" x="402" y="96" text-anchor="middle">D</text>
<text class="c-val" x="402" y="170" text-anchor="middle">S</text>
<text class="c-val" x="354" y="96" text-anchor="middle">G</text>
<line class="c-w" x1="380" y1="76" x2="380" y2="104"/>
<line class="c-w" x1="380" y1="196" x2="380" y2="208"/>
<line class="c-w" x1="369" y1="208" x2="391" y2="208"/>
<line class="c-w" x1="373" y1="213" x2="387" y2="213"/>
<line class="c-w" x1="377" y1="218" x2="383" y2="218"/>
<line class="c-w" x1="380" y1="156" x2="380" y2="196"/>
<line class="c-w" x1="300" y1="156" x2="300" y2="168"/>
<line class="c-w" x1="300" y1="184" x2="300" y2="196"/>
<path class="c-sym" d="M 294 168 L 306 170 L 294 172 L 306 174 L 294 176 L 306 178 L 294 180 L 306 182 L 294 184"/>
<text class="c-val" x="334" y="176" text-anchor="start">R2 10 kΩ</text>
<line class="c-w" x1="300" y1="156" x2="380" y2="156"/>
<line class="c-w" x1="300" y1="196" x2="380" y2="196"/>
<line class="c-w" x1="540" y1="60" x2="540" y2="44"/>
<text class="c-val" x="540" y="40" text-anchor="middle">VCC 12V</text>
<line class="c-w" x1="540" y1="60" x2="540" y2="90"/>
<rect class="c-sym" x="522" y="90" width="36" height="42" rx="4"/>
<text class="c-val" x="540" y="114" text-anchor="middle">线圈</text>
<line class="c-w" x1="540" y1="132" x2="540" y2="156"/>
<line class="c-w" x1="540" y1="156" x2="402" y2="156"/>
<line class="c-w" x1="620" y1="60" x2="620" y2="102"/>
<path class="c-sym" d="M 610 116 L 630 116 L 620 100 Z"/>
<line class="c-w" x1="608" y1="98" x2="632" y2="98"/>
<line class="c-w" x1="620" y1="116" x2="620" y2="156"/>
<text class="c-val" x="644" y="108" text-anchor="start">D1 续流</text>
<line class="c-w" x1="540" y1="60" x2="620" y2="60"/>
<line class="c-w" x1="620" y1="156" x2="540" y2="156"/>
<text class="ts" x="380" y="224" text-anchor="middle">R1 抑尖峰 · R2 保关断 · D1 吸收反电动势</text>
</svg>
<figcaption>图 1：NMOS 低边驱动继电器，D1 为续流二极管</figcaption>
</figure>

- **R1 1 kΩ**：栅极串阻，限制充放电尖峰；
- **R2 10 kΩ**：栅极下拉，MCU 未就绪时管子的确关断；
- **D1**：线圈断电时的能量回路，方向是阴极接 VCC。

## 二、栅极电阻怎么算

栅极电阻主要影响开关速度与 EMI，不是决定导通电流的关键。

```text
栅极驱动电流 ≈ (Vio - Vgs(th)) / R1
3.3 V 逻辑、R1 = 1 kΩ 时约 1～2 mA，IO 完全承受得住
```

阻值太大开关变慢、MOS 发热；太小则边沿过陡、EMI 变大。1 kΩ 是常用起点。

## 三、续流二极管为什么必须加

继电器线圈是电感，电流不能突变。断电瞬间线圈会产生反向电压，可能击穿 MOS。

续流二极管并联在线圈两端，阴极接 VCC、阳极接 MOS 漏极：断电时电流经二极管形成回路，电压被钳在约 0.7 V。

> [!CAUTION] 极性接反会短路
> 二极管接反相当于直接把 VCC 通过二极管接到 MOS，上电就短路。焊接后务必用万用表二极管档确认方向。

<figure class="fig">
<svg viewBox="0 0 760 340" class="dg" role="img" aria-label="图 2：有无续流二极管时 MOS 漏极电压的差别">
<text class="th" x="380" y="30" text-anchor="middle">断电瞬间，漏极电压去了哪里</text>
<line class="ld" x1="300" y1="52" x2="300" y2="272"/>
<text class="ts" x="300" y="46" text-anchor="middle">关断瞬间</text>
<text class="ts" x="40" y="110" dominant-baseline="middle">无续流二极管</text>
<line class="ld" x1="150" y1="110" x2="650" y2="110"/>
<text class="ts" x="658" y="110" dominant-baseline="middle">VCC</text>
<line class="l" x1="150" y1="150" x2="300" y2="150"/>
<line class="l" x1="300" y1="150" x2="300" y2="56"/>
<line class="l" x1="300" y1="56" x2="318" y2="92"/>
<line class="l" x1="318" y1="92" x2="336" y2="106"/>
<line class="l" x1="336" y1="106" x2="370" y2="110"/>
<line class="l" x1="370" y1="110" x2="650" y2="110"/>
<text class="ta" x="400" y="62" dominant-baseline="middle">尖峰可达上百伏</text>
<text class="ts" x="40" y="250" dominant-baseline="middle">有续流二极管</text>
<line class="ld" x1="150" y1="210" x2="650" y2="210"/>
<text class="ts" x="658" y="210" dominant-baseline="middle">VCC</text>
<line class="l" x1="150" y1="250" x2="300" y2="250"/>
<line class="l" x1="300" y1="250" x2="300" y2="204"/>
<line class="l" x1="300" y1="204" x2="650" y2="210"/>
<text class="ta" x="330" y="196" dominant-baseline="middle">钳在 VCC + 0.7 V</text>
<rect class="bg" x="40" y="280" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="298" text-anchor="middle" dominant-baseline="middle">电感电流不能突变，断电瞬间 L·di/dt 把漏极顶到远超 MOS 耐压的电压</text>
<text class="ts" x="380" y="316" text-anchor="middle" dominant-baseline="middle">续流二极管给这股电流一条回路——它不是可选项，是 MOS 的保命件</text>
</svg>
<figcaption>图 2：两条波形的差别就是一只二极管。上面那根尖峰是击穿 MOS 的真凶</figcaption>
</figure>

为什么会有尖峰，用电感的基本关系就能看出来：$u = L\,\mathrm{d}i/\mathrm{d}t$。MOS 关断时电流在微秒级甚至纳秒级内归零，`di/dt` 极大，于是 `u` 可以轻松冲到几十上百伏。一只 30 V 耐压的 MOS 遇到这种尖峰，一次就可能击穿。

加上续流二极管后，电流在线圈和二极管组成的回路里继续流，慢慢被线圈电阻消耗掉，漏极电压被钳在 `VCC + 0.7 V`。代价是**释放变慢**——继电器断开时间会延长几毫秒。

| 方案 | 钳位电压 | 释放速度 | 适用 |
| --- | --- | --- | --- |
| 只用二极管 | VCC + 0.7 V | 最慢 | 普通继电器，最常见 |
| 二极管串电阻 | VCC + I·R | 中等 | 需要快一点的场合 |
| TVS / 齐纳 | 钳到指定电压 | 快 | 高速开关、对释放时间敏感 |

> [!TIP] 二极管选型按两个数
> 耐压要大于 VCC 的两倍（12 V 系统选 1N4148 的 100 V 或 1N4007 的 1000 V 都行），> 正向电流要大于线圈工作电流。开关频率高时还要选快恢复二极管，> 1N4007 的反向恢复时间有几微秒，PWM 驱动电机时太慢，应该用肖特基或快恢复管。

## 四、驱动直流电机

电机与继电器类似，但要考虑正反转，通常用 H 桥（如 L298N、TB6612）。

- PWM 控制速度，方向引脚控制 H 桥对角线导通；
- 换向时必须先刹车再反向，避免瞬间大电流；
- 电机电源与 MCU 电源共地，但走线分开。

## 例子：选一个驱动 12 V 继电器的 MOS

继电器线圈电流约 70 mA，电源 12 V，IO 为 3.3 V：

```text
电压余量：Vds ≥ 2 × 12 V = 24 V → 选 30 V 以上
电流余量：Id ≥ 2 × 70 mA = 140 mA → 选 500 mA 以上
导通电阻：Rds(on) 在 Vgs=3.3 V 时要足够小
逻辑电平：选标称 3.3 V 驱动的型号，不能用只在 10 V 下完全导通的管子
```

验证：导通时量 MOS 漏源电压，应接近 0 V；若接近 1 V 以上，说明没有完全导通，会发热。

## 深化：感性负载的伤害发生在断电瞬间

- 闭合时一切正常，断开时才是考验；续流二极管保护的是开关管。
- MOS 选型看 Vds 耐压与 Id 电流，至少留 2 倍余量。
- 继电器触点iov 也有寿命限制，频繁通断要选固态继电器。

> [!TIP] 先接二极管再上电
> 线圈类负载的极性错误往往在第一次断电时就损坏器件。

## 进阶：米勒平台与开关损耗

MOS 导通并不是瞬间完成的，栅极电压会卡在**米勒平台**一段时间，此时漏源电压与电流同时较大，开关损耗集中在这一刻。

- 栅极电阻越大，平台越长，损耗越大，但 EMI 越小；
- 高频率 PWM 场景需要专用栅极驱动芯片，提供几百 mA 的充放电电流；
- 选型要看 Qg（栅极电荷）而不只是 Rds(on)，低 Qg 更适合高频。

感性负载还要关注钳位：续流二极管会让电流缓慢衰减，继电器释放变慢；需要快速释放时可用 TVS 或二极管串稳压管，代价是更高的电压应力。

## 延伸阅读

- [步进电机：驱动、细分与加减速](#/periph/stepper)：STEP/DIR 驱动、细分与梯形加减速

## 常见坑

1. IO 直接驱动继电器
2. 续流二极管接反
3. 栅极悬空没有下拉
4. MOS 耐压余量不足
5. 电机电源与 MCU 不共地

## 自测题


> [!QUESTION] 低边开关是什么意思？
> 开关接在负载与 GND 之间；负载一端接电源，另一端由 MOS/三极管控制接地。

> [!QUESTION] 续流二极管的作用是什么？
> 为感性负载断电时的电流提供回路，把反向电压钳位，保护开关管不被击穿。

> [!QUESTION] 栅极串 1 kΩ 电阻的作用是什么？
> 限制栅极充放电尖峰、抑制 EMI 与振荡；阻值过大会让开关变慢、MOS 发热。

> [!QUESTION] 为什么栅极要加下拉电阻？
> MCU 未初始化或引脚悬空时明确关断 MOS，避免误导通。
