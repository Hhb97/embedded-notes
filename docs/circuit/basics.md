---
level: 基础
tags: [电路, 电阻, 电容, LED, 三极管, MOS管, 欧姆定律]
summary: 从电阻、电容、LED 到三极管与 MOS 的符号和读图方法，配两个可直接照着算的电路例子。
---

# 常用元件与电路读图

> [!ABSTRACT] 一句话版本
> - 读原理图先认符号，再问三件事：电流从哪来、经过什么、回到哪里。
> - 限流电阻按欧姆定律算，功率按 `I²R` 验算；两个都要算，只算一个会烧元件。
> - 电容看容值与耐压，MOS 看 Vgs 与导通电阻，LED 看压降与最大电流。

## 一、先看懂四个符号

原理图不是画实物，而是用符号表达连接关系。下面四个符号覆盖了嵌入式里八成的电路：

<figure class="fig">
<svg viewBox="0 0 760 230" class="dg" role="img" aria-label="图 1：电阻、电容、LED 与 NMOS 的常见画法">
<text class="ts" x="380" y="22" text-anchor="middle">符号长得可以不同，连接关系才是关键</text>
<line class="c-w" x1="50" y1="150" x2="62" y2="150"/>
<line class="c-w" x1="188" y1="150" x2="200" y2="150"/>
<path class="c-sym" d="M 62 144 L 77.8 156 L 93.5 144 L 109.2 156 L 125 144 L 140.8 156 L 156.5 144 L 172.2 156 L 188 144"/>
<text class="c-val" x="125" y="136" text-anchor="middle">R 电阻</text>
<line class="c-w" x1="300" y1="120" x2="300" y2="144"/>
<line class="c-w" x1="300" y1="156" x2="300" y2="180"/>
<line class="c-w" x1="288" y1="144" x2="312" y2="144"/>
<line class="c-w" x1="288" y1="156" x2="312" y2="156"/>
<text class="c-val" x="326" y="150" text-anchor="start">C 电容</text>
<line class="c-w" x1="430" y1="115" x2="430" y2="138"/>
<path class="c-sym" d="M 420 138 L 440 138 L 430 152 Z"/>
<line class="c-w" x1="418" y1="154" x2="442" y2="154"/>
<line class="c-w" x1="430" y1="154" x2="430" y2="185"/>
<line class="c-w" x1="444" y1="136" x2="456" y2="126"/>
<line class="c-w" x1="449" y1="136" x2="461" y2="126"/>
<text class="c-val" x="464" y="144" text-anchor="start">LED</text>
<line class="c-w" x1="568" y1="150" x2="582" y2="150"/>
<line class="c-w" x1="582" y1="124" x2="582" y2="176"/>
<line class="c-w" x1="594" y1="124" x2="594" y2="176"/>
<line class="c-w" x1="594" y1="124" x2="612" y2="124"/>
<line class="c-w" x1="594" y1="176" x2="612" y2="176"/>
<text class="c-val" x="612" y="116" text-anchor="middle">D</text>
<text class="c-val" x="612" y="190" text-anchor="middle">S</text>
<text class="c-val" x="564" y="116" text-anchor="middle">G</text>
<text class="c-val" x="564" y="190" text-anchor="start">Q1</text>
<text class="ts" x="125" y="190" text-anchor="middle">阻值 / 功率</text>
<text class="ts" x="300" y="200" text-anchor="middle">容值 / 耐压</text>
<text class="ts" x="430" y="205" text-anchor="middle">压降 / 电流</text>
<text class="ts" x="590" y="205" text-anchor="middle">Vgs / 导通电阻</text>
</svg>
<figcaption>图 1：电阻、电容、LED 与 NMOS 的常见画法</figcaption>
</figure>

- **电阻**：阻碍电流，标阻值与功率；
- **电容**：隔直流通交流，标容值与耐压；
- **LED**：有方向，阳极接高电位侧，标压降与最大电流；
- **NMOS**：栅极电压控制漏源导通，标 Vgs 与 Rds(on)。

## 二、读图的三个问题

拿到一张原理图，按这个顺序问：

1. **电从哪来**：VCC 是 5 V 还是 3.3 V？有没有经过 LDO？
2. **经过什么**：电阻限流、电容滤波、二极管防反接、三极管驱动？
3. **回到哪里**：GND 是否共地？开关控制的是高边还是低边？

> [!TIP] 先找 GND 符号
> 很多初学者看不懂图，是因为没先找到地。找到地之后，电流路径立刻清楚。

## 三、例子：算一个 LED 限流电阻

5 V 电源点亮红色 LED（压降约 2 V），期望电流 3 mA：

```text
R = (VCC - Vf) / I = (5 - 2) / 0.003 ≈ 1000 Ω
P = I² × R = 0.003² × 1000 = 0.009 W
```

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 2：5 V 点亮红色 LED 的完整回路">
<line class="c-w" x1="300" y1="34" x2="300" y2="18"/>
<text class="c-val" x="300" y="14" text-anchor="middle">VCC</text>
<line class="c-w" x1="300" y1="34" x2="300" y2="46"/>
<line class="c-w" x1="300" y1="80" x2="300" y2="92"/>
<path class="c-sym" d="M 294 46 L 306 50.2 L 294 54.5 L 306 58.8 L 294 63 L 306 67.2 L 294 71.5 L 306 75.8 L 294 80"/>
<text class="c-val" x="334" y="63" text-anchor="start">R1 1 kΩ</text>
<line class="c-w" x1="300" y1="92" x2="300" y2="110"/>
<path class="c-sym" d="M 290 110 L 310 110 L 300 124 Z"/>
<line class="c-w" x1="288" y1="126" x2="312" y2="126"/>
<line class="c-w" x1="300" y1="126" x2="300" y2="152"/>
<line class="c-w" x1="314" y1="108" x2="326" y2="98"/>
<line class="c-w" x1="319" y1="108" x2="331" y2="98"/>
<text class="c-val" x="334" y="116" text-anchor="start">红色 LED</text>
<line class="c-w" x1="300" y1="152" x2="300" y2="164"/>
<line class="c-w" x1="289" y1="164" x2="311" y2="164"/>
<line class="c-w" x1="293" y1="169" x2="307" y2="169"/>
<line class="c-w" x1="297" y1="174" x2="303" y2="174"/>
<text class="c-val" x="470" y="70" text-anchor="middle">I = 3 mA</text>
<text class="c-val" x="470" y="100" text-anchor="middle">P_R = 9 mW</text>
<text class="c-val" x="470" y="130" text-anchor="middle">选 1/4 W</text>
<rect class="bg" x="20" y="182" width="720" height="22" rx="7"/>
<text class="ts" x="380" y="193" text-anchor="middle" dominant-baseline="middle">选 1 kΩ / 1/4 W 电阻即可，留一倍余量更稳</text>
</svg>
<figcaption>图 2：5 V 点亮红色 LED 的完整回路</figcaption>
</figure>

结论：选 **1 kΩ、1/4 W** 的电阻。若想更亮，把电阻降到 510 Ω，电流约 5.9 mA，仍在常见 LED 的 20 mA 上限内。

## 四、单位与标注要看清

| 标注 | 含义 | 常见错误 |
| --- | --- | --- |
| `104` | 10 × 10⁴ pF = 100 nF | 当成 104 μF |
| `473` | 47 × 10³ pF = 47 nF | 忽略末位是倍率 |
| `1R0` | 1.0 Ω | 读成 10 Ω |
| `10V 100u` | 100 μF / 10 V 耐压 | 忽略耐压 |

## 例子：把 LED 换成蜂鸣器

5 V 有源蜂鸣器需要约 20 mA，直接用 IO 驱动不可靠。用 NPN 三极管低边驱动：

```text
基极电阻 R = (5 - 0.7) / 0.004 mA ≈ 1 kΩ
按 hFE = 50 估算：Ic ≈ 4 mA × 50 = 200 mA，足够
```

接法：IO → 1 kΩ → 基极；集电极接蜂鸣器负极，蜂鸣器正极接 5 V；发射极接地。

验证：万用表量基极约 0.7 V，蜂鸣器两端约 5 V；IO 输出低时三极管截止，蜂鸣器不响。

## 深化：数值要留余量，不要卡上限

- 电阻功率算出来 9 mW，就选 1/4 W（250 mW），余量接近 25 倍。
- 电容耐压要高于实际电压的 1.5～2 倍，尤其是电解电容。
- LED 电流按 60%～80% 最大值设计，寿命和一致性都更好。

> [!TIP] 器件参数不是越快越大越好
> 限流电阻选小了会过流，电容耐压选低了会击穿，余量是可靠性的一部分。

## 进阶：寄生参数与降额

原理图上的电阻、导线、电容都是理想符号，实际电路不是：

- 电阻有寄生电感，高频下不再是纯电阻；
- 电解电容有 ESR，纹波电流大会发热；
- 面包板与长导线有几十 nH 电感与几 pF 电容，足以影响高速边沿。

降额设计是可靠性的核心：电阻功率用不超过额定的 50%，电容耐压留 2 倍，半导体结温留 20～30 ℃ 余量。器件“能用”与“用五年还能用”之间，差的就是降额。

## 常见坑

1. 只看阻值不看功率
2. LED 接反仍通电
3. 电容耐压按 5 V 电路选 6.3 V
4. 把 104 读成 104 μF
5. NMOS 的栅极悬空

## 自测题


> [!QUESTION] 读原理图时应该先问哪三个问题？
> 电从哪来（电源电压）、经过什么（限流/滤波/驱动）、回到哪里（是否共地、控制高边还是低边）。

> [!QUESTION] 5 V 点亮压降 2 V 的红色 LED，期望 3 mA，限流电阻取多少？
> 约 1 kΩ；功率 I²R = 9 mW，选 1/4 W 电阻有足够余量。

> [!QUESTION] 电容标注 104 表示多少？
> 10 × 10⁴ pF = 100 nF；末位是倍率，不是直接读数。

> [!QUESTION] NMOS 栅极为什么不能悬空？
> 悬空时栅极电荷会被噪声影响，管子可能误导通；应加下拉电阻明确关断状态。
