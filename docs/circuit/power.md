---
level: 基础
tags: [电源, LDO, DC-DC, 去耦电容, TVS, 纹波]
summary: 从 LDO 的发热公式到 Buck 效率、去耦电容布局、反接与 TVS 保护，12 V 转 3.3 V 的两种方案手算对比。
---

# 电源与稳压：LDO、DC-DC 与去耦

> [!ABSTRACT] 一句话版本
> - LDO 把压差全部变成热：`P = (Vin − Vout) × I`；压差大、电流大就该上 Buck。
> - 每个电源脚旁放一颗 0.1 µF 去耦电容，再配一颗 µF 级的储能电容；位置比容值更重要。
> - 电源异常的症状五花八门（复位、串口乱码、ADC 抖动），排查先用示波器看电源纹波与上电波形。

## 一、为什么电源要先设计

手册里的「Vdd = 3.3 V」是前提，不是保证：电源要在满载、瞬态、上下电时都守住。常见现象与电源的关系：

| 现象 | 常见电源原因 |
| --- | --- |
| 偶尔复位，带负载（Wi-Fi 发射、电机启动）时更频繁 | 电流突变拉低 Vdd，触发 BOR / 看门狗 |
| 串口偶发乱码、丢包 | 电源纹波耦合进时钟或 IO 阈值 |
| ADC 读数抖几十个 LSB | 基准即电源，纹波直接进了采样 |

## 二、LDO：最简单，也最烫

LDO（低压差线性稳压器）内部是一个调整管加误差放大器：调整管像可变电阻，把多余的电压「吃掉」，输出稳定。**输入电流等于输出电流**，所以耗散功率为：

```text
P = (Vin − Vout) × Iout  （再加上 Vin × Iq，Iq 为静态电流，通常很小）
效率 η = Vout / Vin
```

- **压差（dropout）**：Vin 必须比 Vout 至少高出这个值，否则输出跟着输入往下掉。老式 1117 系列约 1.1～1.3 V，新型 LDO 可低到 100～300 mV，以器件手册为准。
- **输出电容**：LDO 环路要靠输出电容稳定。老式器件（如 1117 系列）对电容 ESR 有范围要求，纯陶瓷可能振荡；新型 LDO 多支持陶瓷电容，以手册为准。

<figure class="fig">
<svg viewBox="0 0 760 232" class="dg" role="img" aria-label="图 1：LDO 典型电路：输入输出电容与去耦">
<text class="ts" x="380" y="20" text-anchor="middle">线性稳压器：输入输出各一颗电容，GND 共地</text>
<line class="c-w" x1="60" y1="80" x2="270" y2="80"/>
<line class="c-w" x1="390" y1="80" x2="680" y2="80"/>
<line class="c-w" x1="60" y1="150" x2="700" y2="150"/>
<rect class="c-ic" x="270" y="56" width="120" height="48"/>
<text class="c-title" x="330" y="80" text-anchor="middle">LDO</text>
<text class="ts" x="330" y="96" text-anchor="middle">IN        OUT</text>
<line class="c-w" x1="330" y1="104" x2="330" y2="150"/>
<line class="c-w" x1="150" y1="80" x2="150" y2="112.0"/>
<line class="c-w" x1="138" y1="112.0" x2="162" y2="112.0"/>
<line class="c-w" x1="138" y1="118.0" x2="162" y2="118.0"/>
<line class="c-w" x1="150" y1="118.0" x2="150" y2="150"/>
<circle class="c-dot" cx="150" cy="80" r="3"/>
<circle class="c-dot" cx="150" cy="150" r="3"/>
<line class="c-w" x1="470" y1="80" x2="470" y2="112.0"/>
<line class="c-w" x1="458" y1="112.0" x2="482" y2="112.0"/>
<line class="c-w" x1="458" y1="118.0" x2="482" y2="118.0"/>
<line class="c-w" x1="470" y1="118.0" x2="470" y2="150"/>
<circle class="c-dot" cx="470" cy="80" r="3"/>
<circle class="c-dot" cx="470" cy="150" r="3"/>
<line class="c-w" x1="560" y1="80" x2="560" y2="112.0"/>
<line class="c-w" x1="548" y1="112.0" x2="572" y2="112.0"/>
<line class="c-w" x1="548" y1="118.0" x2="572" y2="118.0"/>
<line class="c-w" x1="560" y1="118.0" x2="560" y2="150"/>
<circle class="c-dot" cx="560" cy="80" r="3"/>
<circle class="c-dot" cx="560" cy="150" r="3"/>
<line class="c-w" x1="680" y1="80" x2="680" y2="108"/>
<rect class="c-ic" x="650" y="108" width="60" height="30"/>
<text class="ts" x="680" y="127" text-anchor="middle">MCU</text>
<line class="c-w" x1="680" y1="138" x2="680" y2="150"/>
<text class="c-val" x="40" y="72" text-anchor="start">VIN 12 V</text>
<text class="c-val" x="412" y="72" text-anchor="start">VOUT 3.3 V</text>
<text class="c-val" x="150" y="182" text-anchor="middle">Cin 10 µF</text>
<text class="c-val" x="470" y="182" text-anchor="middle">Cout 10 µF</text>
<text class="c-val" x="560" y="200" text-anchor="middle">0.1 µF 紧贴 VDD</text>
<line class="c-w" x1="330" y1="150" x2="330" y2="160"/>
<line class="c-w" x1="320" y1="160" x2="340" y2="160"/>
<line class="c-w" x1="324" y1="165" x2="336" y2="165"/>
<line class="c-w" x1="328" y1="170" x2="332" y2="170"/>
<text class="ts" x="150" y="218" text-anchor="middle">IN 与 GND 脚旁就近放，滤掉输入线上的毛刺</text>
<text class="ts" x="530" y="218" text-anchor="middle">输出电容按手册要求选容值与 ESR</text>
</svg>
<figcaption>图 1：LDO 的 Cin、Cout 决定稳定性与瞬态响应，0.1 µF 去耦电容放在负载 VDD 脚旁</figcaption>
</figure>

## 三、Buck：把热变成电流

Buck（降压型 DC-DC）让开关 Q 以固定频率通断，电感储能、续流，输出电容滤波。理想占空比 `D ≈ Vout / Vin`；输出功率不变时，输入电流按电压比下降，所以效率高、基本不发热。

<figure class="fig">
<svg viewBox="0 0 760 228" class="dg" role="img" aria-label="图 2：Buck 降压变换器框图">
<text class="c-val" x="70" y="82" text-anchor="middle">VIN 12 V</text>
<line class="l" x1="100" y1="82" x2="130" y2="82" marker-end="url(#arr)"/>
<rect class="b3" x="130" y="60" width="100" height="44"/>
<text class="tb" x="180" y="86" text-anchor="middle">开关 Q</text>
<line class="l" x1="230" y1="82" x2="290" y2="82" marker-end="url(#arr)"/>
<circle class="c-dot" cx="260" cy="82" r="4"/>
<text class="ts" x="260" y="50" text-anchor="middle">SW 节点</text>
<rect class="b1" x="290" y="60" width="100" height="44"/>
<text class="tb" x="340" y="86" text-anchor="middle">电感 L</text>
<line class="l" x1="390" y1="82" x2="450" y2="82" marker-end="url(#arr)"/>
<rect class="b2" x="450" y="60" width="100" height="44"/>
<text class="tb" x="500" y="86" text-anchor="middle">Cout</text>
<line class="l" x1="550" y1="82" x2="610" y2="82" marker-end="url(#arr)"/>
<rect class="b5" x="610" y="60" width="120" height="44"/>
<text class="tb" x="670" y="86" text-anchor="middle">VOUT 3.3 V</text>
<line class="l" x1="260" y1="86" x2="260" y2="140" marker-end="url(#arr)"/>
<rect class="b" x="210" y="140" width="120" height="44"/>
<text class="ts" x="270" y="166" text-anchor="middle">续流管 / 同步 MOS</text>
<rect class="b4" x="30" y="140" width="150" height="44"/>
<text class="tb" x="105" y="160" text-anchor="middle">PWM 控制器</text>
<text class="ts" x="105" y="178" text-anchor="middle">误差放大 + 比较</text>
<line class="la" x1="150" y1="140" x2="150" y2="104" marker-end="url(#arr-a)"/>
<text class="ts" x="166" y="128" text-anchor="start">PWM 驱动</text>
<circle class="c-dot" cx="570" cy="82" r="3"/>
<line class="ld" x1="570" y1="82" x2="570" y2="212"/>
<line class="ld" x1="570" y1="212" x2="105" y2="212"/>
<line class="ld" x1="105" y1="212" x2="105" y2="184" marker-end="url(#arr)"/>
<text class="ts" x="340" y="206" text-anchor="middle">FB：分压采样输出，控制器据此调整占空比</text>
<text class="ts" x="450" y="168" text-anchor="middle">D ≈ VOUT/VIN = 27.5%</text>
</svg>
<figcaption>图 2：开关 Q 以占空比 D 斩波，电感与电容平滑成直流，反馈环路稳住输出</figcaption>
</figure>

代价是纹波与开关噪声。电感电流纹波 `ΔI = (Vin − Vout) × D / (L × fsw)`；输出纹波约为 `ΔI / (8 × fsw × C)` 加 `ΔI × ESR`，开关沿另有几十 mV 的尖峰，只能靠实测。

| 对比项 | LDO | Buck |
| --- | --- | --- |
| 效率 | = Vout / Vin，压差大时很低 | 通常 85%～95%（以手册曲线为准） |
| 噪声 | 很低，适合给模拟电路 / ADC 基准供电 | 有开关纹波与尖峰 |
| 外围 | 2～3 颗电容，布局简单 | 电感、二极管 / 同步 MOS、反馈电阻，布局敏感 |
| 选型结论 | 压差小、电流小、要低噪声 | 压差大、电流大、电池供电 |

常见组合是**先 Buck 降到接近目标，再用 LDO 给模拟部分稳压和滤波**。

## 四、去耦电容：放在哪比放多大重要

数字电路翻转时电流在纳秒级突变，走线电感来不及供电，电压就掉。去耦电容是芯片身边的「小水库」：

- **每个 VDD / VDDA 脚旁放一颗 0.1 µF（104）**，紧挨管脚，走线短而粗，回流到 GND 过孔要近；
- 板级再放一颗 4.7～10 µF 储能电容；
- 容值要看 **DC 偏置效应**：陶瓷 MLCC 加直流电压后容值会大幅下降，10 µF / 6.3 V 的小封装在 3.3 V 下可能只剩一半左右，选耐压留足余量；
- 不是并联越多越好，不同容值并联可能反谐振，布局先于堆料；VDDA 的滤波以芯片手册为准。

## 五、保护、上电顺序与掉电

- **反接保护**：串联肖特基二极管最简单，代价是 0.3～0.5 V 压降（150 mA 时耗散约 0.05～0.08 W）；P-MOS 方案在正端串联（漏极接输入、源极接负载，栅极经电阻接地），压降只有 `I × Rds(on)`，更省。
- **浪涌与静电**：电源入口并联 TVS（如 SMBJ 系列，反向关断电压略高于最高工作电压），前面串保险丝或自恢复保险丝，钳位电压必须低于后级耐压。
- **上电顺序**：某路 IO 先有电、芯片本身没电，会经内部钳位二极管反灌；有顺序要求的用使能脚（EN）和电源就绪脚（PG）串起来，以手册为准。
- **掉电（brown-out）**：电压缓慢跌落时 MCU 可能在欠压下乱跑，甚至把 Flash 写坏。启用内置的 BOR / PVD（STM32 的可编程电压检测），并在掉电前保存关键数据，见 [数据采集器：SD 卡、RTC 与掉电保护](#/project/data-logger)。

## 六、示波器怎么测纹波

1. 把通道设为 **AC 耦合**，垂直档 10～50 mV/div，开 **20 MHz 带宽限制**；
2. 探头**去掉长地线夹**，用探头帽上的地弹簧，直接顶在输出电容两端；长地线环会把空间噪声当纹波显示，凭空多出几十 mV；
3. 量峰峰值与开关沿尖峰，空载、典型、满载各量一次。

3.3 V 的 12 位 ADC，1 LSB = 3.3 V / 4096 ≈ 0.806 mV：50 mV 的纹波约等于 62 LSB，电源不干净，ADC 位数再高也没用。

## 例子：12 V 转 3.3 V、150 mA，LDO 与 Buck 对比

```text
LDO：P损 = (12 − 3.3) × 0.15 = 1.305 W   输入功率 12 × 0.15 = 1.8 W   η = 3.3 / 12 = 27.5%
      假设热阻 θJA = 60 °C/W（以封装手册与铜箔面积为准）：ΔTj = 1.305 × 60 ≈ 78 °C
      环境 25 °C 时 Tj ≈ 103 °C；环境 50 °C 时 ≈ 128 °C，超过常见的 125 °C 上限

Buck（η 取 90%）：Pout = 3.3 × 0.15 = 0.495 W   Pin = 0.495 / 0.9 = 0.55 W   损耗 0.055 W
      输入电流 0.55 / 12 ≈ 46 mA     D = 3.3 / 12 = 27.5%
      取 L = 47 µH、fsw = 1 MHz：ΔI = (12 − 3.3) × 0.275 / (47e-6 × 1e6) ≈ 51 mA（约 34% 负载）
      峰值电流 ≈ 150 + 51 / 2 ≈ 176 mA，电感饱和电流留 1.5～2 倍，选 300 mA 以上
      输出电容 22 µF、ESR 10 mΩ：ΔV ≈ 0.051 / (8 × 1e6 × 22e-6) + 0.051 × 0.01 ≈ 0.8 mV（理论值，实测含尖峰）
```

<figure class="fig">
<svg viewBox="0 0 760 244" class="dg" role="img" aria-label="图 3：12 V 转 3.3 V：LDO 与 Buck 的耗散功率随电流变化">
<line class="l" x1="90" y1="200" x2="700" y2="200"/>
<line class="l" x1="90" y1="40" x2="90" y2="200"/>
<line class="l" x1="90" y1="200" x2="90" y2="205"/>
<text class="ts" x="90" y="224" text-anchor="middle">0</text>
<line class="l" x1="290" y1="200" x2="290" y2="205"/>
<text class="ts" x="290" y="224" text-anchor="middle">100</text>
<line class="l" x1="490" y1="200" x2="490" y2="205"/>
<text class="ts" x="490" y="224" text-anchor="middle">200</text>
<line class="l" x1="690" y1="200" x2="690" y2="205"/>
<text class="ts" x="690" y="224" text-anchor="middle">300</text>
<line class="l" x1="85" y1="145" x2="90" y2="145"/>
<text class="ts" x="76" y="149" text-anchor="end">1 W</text>
<line class="l" x1="85" y1="90" x2="90" y2="90"/>
<text class="ts" x="76" y="94" text-anchor="end">2 W</text>
<text class="ts" x="700" y="240" text-anchor="end">负载电流 mA</text>
<text class="ts" x="90" y="32" text-anchor="start">耗散功率</text>
<line class="ld" x1="90" y1="145" x2="700" y2="145"/>
<text class="ts" x="696" y="141" text-anchor="end">小封装约 1 W（量级示意）</text>
<line class="la" x1="90" y1="200" x2="690" y2="56.5"/>
<line class="l" x1="90" y1="200" x2="690" y2="193.9"/>
<circle class="c-dot" cx="390" cy="128.2" r="4"/>
<text class="ta" x="398" y="142.2" text-anchor="start">LDO 150 mA：1.3 W</text>
<text class="ta" x="682" y="60.5" text-anchor="end">LDO 12→3.3 V</text>
<circle class="c-dot" cx="390" cy="197.0" r="4"/>
<text class="ts" x="390" y="185" text-anchor="middle">Buck（η = 90%）150 mA：0.055 W</text>
</svg>
<figcaption>图 3：LDO 的损耗随电流线性上升（压差 8.7 V × I），Buck 在同一电流下只有几十 mW</figcaption>
</figure>

结论：LDO 方案元件最少，但 1.3 W 的热量需要大铜箔或散热片；Buck 只损耗 55 mW，输入电流还从 150 mA 降到 46 mA，适合电池供电。若系统里有低噪声模拟部分，再串一颗 LDO 做后级。

## 深化：压差大时，LDO 的热往哪放

当 Vin 与 Vout 压差大、电流又不能降，常见做法是**两级降压**：先 Buck 12 V → 5 V，再 LDO 5 V → 3.3 V，LDO 只需承担 `(5 − 3.3) × 0.15 = 0.255 W`，温升降到约 15 °C（同样按 60 °C/W 估算）。

在 LDO 前串功率电阻（R ≈ 4 V / 0.15 A ≈ 27 Ω，耗散约 0.6 W）只是把热从芯片挪到电阻，总损耗不变，不推荐。

选型口诀：先算 `(Vin − Vout) × I`，超过 0.5 W 就想想是不是该换 Buck；布局见 [PCB 设计入门要点](#/advanced/pcb)。

## 常见坑

1. 只算压降不算发热：LDO 手摸烫手，热关断后系统间歇复位。
2. 去耦电容离芯片太远，或回流过孔绕远路，开关时电源仍然跌落。
3. 用大纯陶瓷电容给老式 LDO 做输出电容，造成振荡。
4. 示波器用长地夹测纹波，把空间噪声当成纹波。
5. 电源入口无反接与浪涌保护，插错一次整板报废。

## 自测题

> [!QUESTION] 12 V 输入、3.3 V / 150 mA 输出，LDO 的损耗和效率是多少？
> P = (12 − 3.3) × 0.15 = 1.305 W；效率 η = 3.3 / 12 = 27.5%。按 60 °C/W 估算温升约 78 °C，需要大铜箔或改用 Buck。

> [!QUESTION] 什么情况下选 Buck 而不是 LDO？
> 压差大、电流大、电池供电、对效率或发热有要求时选 Buck；压差小、电流小、需要低噪声（如 ADC 基准、射频前端）时选 LDO。

> [!QUESTION] 0.1 µF 去耦电容为什么要紧贴电源脚？
> 走线有电感，距离越远电容越难在纳秒级响应电流突变；回路短才能让高频电流就近从电容取，而不是绕回电源。

> [!QUESTION] 示波器测纹波为什么不用长地夹线？
> 长地线与探头尖端围成环路，像天线一样收进空间噪声，显示出并不存在的尖峰；用地弹簧顶在电容两端才测得准。
