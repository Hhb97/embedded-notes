---
level: 深入
tags: [PCB, 布局, 回流, 接地, 去耦, 可制造性]
summary: 从原理图到出图的流程，讲清叠层、元件摆放优先级、回流路径与地平面连续性、线宽载流、差分与高速入门、热过孔、DFM 和发板前检查表。
---

# PCB 设计入门要点：布局、回流与地

> [!ABSTRACT] 一句话版本
> - 信号的电流**一定要回来**：高频回流紧贴信号线下方的参考平面，地平面一旦被割断，回路面积变大，辐射和串扰就跟着变大。
> - 布局比布线重要：先摆去耦、晶振、电源，再走线；去耦电容靠近引脚，晶振短而对称。
> - 发板前用检查表过一遍：封装方向、上下拉、5 V 容忍、启动引脚、测试点，这些「低级错误」才是最常见的返工原因。

## 一、从原理图到出图的流程

1. 原理图完成 → ERC 检查 → **逐个核对封装**（尺寸、引脚号、方向，用 1:1 打印纸比对实物）；
2. 更新到 PCB：定板框、安装孔、接口位置（先满足机械）；
3. 定叠层与线宽线距规则（按板厂能力，以厂商规格为准）；
4. 布局 → 关键信号（晶振、USB、时钟）→ 电源与地 → 其余走线；
5. DRC → 丝印整理 → 输出 Gerber、钻孔、BOM、坐标文件 → 与板厂在线审核 → 打样。

每一步做完都要回头检查，比一次性布完再返工便宜得多。

## 二、叠层：两层还是四层

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 1：两层板与四层板的叠层结构对比，四层板有完整的地平面与电源平面">
<text class="th" x="190" y="22" text-anchor="middle">两层板（约 1.6 mm）</text>
<text class="th" x="570" y="22" text-anchor="middle">四层板（约 1.6 mm）</text>
<rect class="b3" x="40" y="60" width="300" height="20" rx="2"/>
<rect class="b" x="40" y="80" width="300" height="130" rx="2"/>
<rect class="b3" x="40" y="210" width="300" height="20" rx="2"/>
<text class="ts" x="190" y="70" text-anchor="middle" dominant-baseline="middle">Top：元件 + 信号 + 局部铺铜</text>
<text class="ts" x="190" y="145" text-anchor="middle" dominant-baseline="middle">FR-4 介质（整板约 1.6 mm）</text>
<text class="ts" x="190" y="220" text-anchor="middle" dominant-baseline="middle">Bottom：尽量完整的地铺铜</text>
<rect class="b3" x="420" y="48" width="300" height="20" rx="2"/>
<rect class="b" x="420" y="68" width="300" height="20" rx="2"/>
<rect class="b2" x="420" y="88" width="300" height="20" rx="2"/>
<rect class="b" x="420" y="108" width="300" height="84" rx="2"/>
<rect class="b4" x="420" y="192" width="300" height="20" rx="2"/>
<rect class="b" x="420" y="212" width="300" height="20" rx="2"/>
<rect class="b3" x="420" y="232" width="300" height="20" rx="2"/>
<text class="ts" x="570" y="58" text-anchor="middle" dominant-baseline="middle">L1 Top：信号 + 元件</text>
<text class="ts" x="570" y="78" text-anchor="middle" dominant-baseline="middle">半固化片（很薄，约 0.1～0.2 mm）</text>
<text class="ts" x="570" y="98" text-anchor="middle" dominant-baseline="middle">L2：完整 GND 平面</text>
<text class="ts" x="570" y="150" text-anchor="middle" dominant-baseline="middle">芯板（占大部分厚度）</text>
<text class="ts" x="570" y="202" text-anchor="middle" dominant-baseline="middle">L3：电源平面 / 走线</text>
<text class="ts" x="570" y="222" text-anchor="middle" dominant-baseline="middle">半固化片</text>
<text class="ts" x="570" y="242" text-anchor="middle" dominant-baseline="middle">L4 Bottom：信号 + 元件</text>
<text class="ts" x="190" y="262" text-anchor="middle">信号离最近的地很远，回路大</text>
<text class="ts" x="570" y="272" text-anchor="middle">信号紧邻 GND，回路小，阻抗可控</text>
</svg>
<figcaption>图 1：叠层对比。四层板的关键价值是 L1 与 L2 间距很小，信号的回流路径就在正下方</figcaption>
</figure>

| 项目 | 两层板 | 四层板（信号/GND/电源/信号） |
| --- | --- | --- |
| 成本 | 低 | 约为两层的 1.5～3 倍，打样差距更小（以板厂报价为准） |
| EMC 与回流 | 靠铺铜和小心布线 | 完整地平面，天然更好 |
| 布线难度 | 高密度时要绕、要飞线 | 电源、地直接打孔到平面，容易得多 |
| 阻抗控制 | 很难 | 可由板厂按叠层计算 |
| 适用 | 51 / 简单 STM32、低速、低密度 | USB 高速、多电源、BGA / 细间距、EMC 要求高 |

经验：一个 STM32F103 + 少量外设，两层板、底层铺完整地就能做好；上了 USB 高速、DDR、以太网或 BGA，就应该直接选四层。

## 三、布局：先摆什么

优先级从高到低：**接口与机械 → MCU → 晶振 → 去耦电容 → 电源器件 → 模拟 / 敏感电路 → 其余**。

<figure class="fig">
<svg viewBox="0 0 760 310" class="dg" role="img" aria-label="图 2：MCU、去耦电容与晶振的布局示意，去耦紧贴电源引脚，晶振靠近 MCU 并被地环包围">
<rect class="bg" x="40" y="96" width="180" height="146" rx="8"/>
<text class="ts" x="130" y="112" text-anchor="middle">晶振区：靠近、短线、下方不走线</text>
<rect class="b2" x="68" y="130" width="76" height="32" rx="6"/>
<text class="tb" x="106" y="146" text-anchor="middle" dominant-baseline="middle">8 MHz</text>
<rect class="b3" x="60" y="196" width="40" height="24" rx="4"/>
<rect class="b3" x="112" y="196" width="40" height="24" rx="4"/>
<text class="ts" x="80" y="208" text-anchor="middle" dominant-baseline="middle">C1</text>
<text class="ts" x="132" y="208" text-anchor="middle" dominant-baseline="middle">C2</text>
<line class="l" x1="144" y1="140" x2="300" y2="140"/>
<line class="l" x1="144" y1="154" x2="300" y2="154"/>
<line class="ld" x1="106" y1="162" x2="106" y2="196"/>
<rect class="b1" x="300" y="100" width="180" height="140" rx="8"/>
<text class="th" x="390" y="160" text-anchor="middle" dominant-baseline="middle">STM32 MCU</text>
<text class="ts" x="390" y="182" text-anchor="middle" dominant-baseline="middle">OSC_IN / OSC_OUT ← 左</text>
<rect class="b3" x="310" y="52" width="46" height="24" rx="4"/>
<rect class="b3" x="424" y="52" width="46" height="24" rx="4"/>
<text class="ts" x="333" y="64" text-anchor="middle" dominant-baseline="middle">100 nF</text>
<text class="ts" x="447" y="64" text-anchor="middle" dominant-baseline="middle">100 nF</text>
<line class="la" x1="333" y1="76" x2="333" y2="100"/>
<line class="la" x1="447" y1="76" x2="447" y2="100"/>
<circle class="bf" cx="333" cy="40" r="4"/>
<circle class="bf" cx="447" cy="40" r="4"/>
<text class="ts" x="390" y="38" text-anchor="middle">GND 过孔到地平面</text>
<rect class="b5" x="580" y="108" width="110" height="46" rx="8"/>
<text class="tb" x="635" y="124" text-anchor="middle" dominant-baseline="middle">LDO 3.3 V</text>
<text class="ts" x="635" y="142" text-anchor="middle" dominant-baseline="middle">输入 / 输出电容</text>
<rect class="b3" x="590" y="190" width="90" height="26" rx="4"/>
<text class="ts" x="635" y="203" text-anchor="middle" dominant-baseline="middle">10 µF 储能</text>
<line class="l" x1="580" y1="131" x2="480" y2="131"/>
<line class="ld" x1="635" y1="154" x2="635" y2="190"/>
<text class="ts" x="530" y="122" text-anchor="middle">3V3</text>
<rect class="b4" x="300" y="262" width="180" height="30" rx="7"/>
<text class="ts" x="390" y="277" text-anchor="middle" dominant-baseline="middle">复位 / BOOT0 的 RC 靠近引脚</text>
<rect class="bg" x="520" y="236" width="220" height="56" rx="8"/>
<text class="ts" x="630" y="252" text-anchor="middle">去耦 2～3 mm 内</text>
<text class="ts" x="630" y="270" text-anchor="middle">电流先经过电容再进引脚</text>
</svg>
<figcaption>图 2：布局示意。电容离引脚越近，电流环路越小；晶振的负载电容与走线短而对称</figcaption>
</figure>

**去耦电容**：每个 VDD / VSS 对放一颗 100 nF（0402 或 0603），距离引脚几毫米内，**电源线先经过电容焊盘再到引脚**，电容的 GND 端用过孔就近接到地平面。原因是走线电感约 1 nH/mm：10 mm 的去耦走线就有约 10 nH，开关电流 50 mA 在 2 ns 内变化时，ΔV = L·di/dt = 10 nH × 0.05 A / 2 ns = **0.25 V** 的电源毛刺，足以让逻辑出错。每路电源再并一颗 4.7～10 µF 储能电容，VDDA 与参考电压按手册推荐加滤波（如磁珠 + 1 µF + 100 nF）。

**晶振**：靠近 MCU 的 OSC 引脚，走线短、等长、对称；下方不走其他信号，周围可围一圈接地铜（guard）。负载电容的估算：C1 = C2 = 2 × (C_L − C_stray)，如晶振要求 C_L = 12 pF，板上杂散电容按 3 pF 估，则 C = 2 × (12 − 3) = **18 pF**，以晶振手册与实测起振为准。更多 EMC 原则见 [实时性、EMC 与可靠性](#/advanced/reliability)，最小系统电路见 [STM32 最小系统电路](#/circuit/stm32-min)。

## 四、回流路径与地平面连续性

信号线上有电流出去，就一定有等量电流从地回来。低频时回流走电阻最小的路，**高频时走电感最小的路——紧贴信号线正下方的参考平面**。信号线与回流构成的环路面积越小，辐射越弱、抗干扰越强。

<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 3：左图地平面完整，回流紧贴信号线；右图地平面被开槽，信号跨槽后回流被迫绕行，回路面积大幅增加">
<rect class="b" x="20" y="40" width="350" height="190" rx="8"/>
<rect class="b" x="390" y="40" width="350" height="190" rx="8"/>
<text class="th" x="195" y="26" text-anchor="middle">完整地平面</text>
<text class="th" x="565" y="26" text-anchor="middle">地平面被开槽 / 分割</text>
<circle class="bf" cx="50" cy="100" r="5"/>
<circle class="bf" cx="340" cy="100" r="5"/>
<line class="l" x1="55" y1="100" x2="335" y2="100"/>
<line class="la" x1="335" y1="122" x2="55" y2="122" marker-end="url(#arr-a)"/>
<text class="ts" x="195" y="88" text-anchor="middle">信号线（上层）</text>
<text class="ta" x="195" y="140" text-anchor="middle">回流在正下方</text>
<text class="ts" x="195" y="190" text-anchor="middle">回路面积小，环路电感小</text>
<text class="ts" x="195" y="210" text-anchor="middle">辐射与串扰都小</text>
<rect class="b4" x="540" y="62" width="20" height="130" rx="3"/>
<text class="ts" x="550" y="204" text-anchor="middle">槽</text>
<circle class="bf" cx="420" cy="100" r="5"/>
<circle class="bf" cx="710" cy="100" r="5"/>
<line class="l" x1="425" y1="100" x2="705" y2="100"/>
<line class="la" x1="705" y1="122" x2="705" y2="218"/>
<line class="la" x1="705" y1="218" x2="440" y2="218"/>
<line class="la" x1="440" y1="218" x2="440" y2="122"/>
<line class="la" x1="440" y1="122" x2="425" y2="122" marker-end="url(#arr-a)"/>
<text class="ts" x="620" y="88" text-anchor="middle">信号线跨过槽</text>
<text class="ta" x="620" y="170" text-anchor="middle">回流绕过槽的末端</text>
<text class="ts" x="480" y="150" text-anchor="middle">大环路</text>
<rect class="bg" x="20" y="248" width="720" height="40" rx="8"/>
<text class="ts" x="380" y="262" text-anchor="middle" dominant-baseline="middle">规则：别让信号跨过地平面的槽或分割；必须换层时，在过孔旁就近加缝合地过孔</text>
<text class="ts" x="380" y="278" text-anchor="middle" dominant-baseline="middle">跨槽的信号线等于一个环形天线，EMC 测试常在这里翻车</text>
</svg>
<figcaption>图 3：回流路径。参考平面的缺口迫使回流绕行，环路面积增加，同时让相邻信号共享回流而互相串扰</figcaption>
</figure>

- **信号换层**时回流也要换层：参考平面从 GND 变成电源平面时，在过孔旁放缝合地过孔或小电容给回流一条近路。
- **开槽来源**：大量过孔排成一排会「打孔成槽」；为了「分地」手工割地；电源平面分块。这些都要避免或检查。
- 脉冲边沿越陡越要注意：上升时间 t_r = 1 ns 时，信号的主要谐波可延伸到约 0.35 / t_r ≈ **350 MHz**，所以 8 MHz 的时钟线也可能辐射——看的是边沿，不是时钟频率。

**模拟与数字地**：实用建议是——**整板一个连续的地平面**，靠**分区布局**让数字噪声电流不流经模拟区；不要随手把地平面割成两块再「单点连接」，除非你清楚各自的电流路径。ADC 参考电压、传感器小信号放在远离开关电源和电机驱动的位置；真正需要分地的场合（高精度 ADC 的 AGND / DGND 引脚）按器件手册在芯片下方单点连接。大电流支路（电机、继电器、功率 LED）的回流单独走粗线，在电源入口一点汇合，即**星形接地**，避免大电流压降抬高小信号参考点。

## 五、线宽、载流与压降

IPC-2221 给出经验公式：**I = k · ΔT^0.44 · A^0.725**，I 为电流（A），ΔT 为温升（℃），A 为铜截面积（mil²），k 外层取 0.048、内层取 0.024。

**例：1 A、1 oz 铜（厚 35 µm ≈ 1.378 mil）、温升 10 ℃**

- 外层：A = (1 / (0.048 × 10^0.44))^(1/0.725) ≈ 16.3 mil²，宽度 ≈ 16.3 / 1.378 ≈ 11.8 mil ≈ **0.30 mm**；
- 内层按同公式：约 0.78 mm（该公式对内层偏保守，IPC-2152 考虑了板厚、铜面积和导热，更准确）。

**实际别卡极限**：1 A 的线按 **0.5～1 mm** 画，留足余量。还要算压降：1 oz 铜方阻约 0.49 mΩ/□，0.3 mm 宽、50 mm 长的线是约 167 个方块，R ≈ 82 mΩ，1 A 时压降 82 mV、发热 82 mW；加宽到 1 mm 则约 25 mΩ。过孔载流有限，大电流多打几颗并联，具体以板厂与 IPC 数据为准。

> [!CAUTION] 市电（高压）部分
> 爬电距离（沿板面表面）与电气间隙（空气中）取决于电压、污染等级、材料等级和海拔，必须按安全标准（如 IEC 60664 / 对应产品标准）确定，**不要凭感觉**；开槽可增加爬电距离，隔离电源要选有认证的器件。涉及 AC 220 V 的设计请找有资质的人评审，别让第一块板就接市电。

## 六、高速与差分入门

- **何时要当传输线看**：信号在板上的传播速度约 6～7 ps/mm（FR-4 外层）。边沿 1 ns 时对应约 150 mm，经验上走线超过其 1/6（约 25 mm）就要考虑阻抗匹配与端接。慢速 SPI（几 MHz）问题不大，SPI 20～50 MHz 或时钟线就要走短线、连续参考地，必要时串 22～33 Ω 抑制过冲。
- **等长**：并行总线（如 SDIO、FSMC 数据线）按手册要求控制长度差；SPI 的 SCK 与 MOSI/MISO 常只要求量级上接近，以器件手册为准。
- **USB 2.0 差分对**：D+ / D− 并行走线、等长（差别控制在几 mm 内）、间距保持一致、少换层少过孔、下方是完整地平面；差分阻抗目标 90 Ω，线宽与间距由叠层和介质厚度决定，用板厂的阻抗计算工具；ESD 保护靠近接口；全速设备若 MCU 无内部上拉，D+ 接 1.5 kΩ 上拉（以器件手册为准）。
- **晶振、开关电源电感**等噪声源下方不要走信号，开关电源的功率环路（输入电容—开关管—电感—输出电容）越小越好。

## 七、热设计：热过孔与铺铜

LDO 的耗散 P = (V_in − V_out) × I：5 V 转 3.3 V、200 mA 就是 1.7 V × 0.2 A = **0.34 W**；若封装热阻约几十到一百 ℃/W（以手册为准），温升可达几十度。对策：缩小压差或换 DC-DC；底层铺铜散热；QFN 封装底部焊盘打**热过孔阵列**（如 0.3 mm 孔、1 mm 间距）连到地平面；过孔放在焊盘内要防焊锡流失（塞孔或用小孔，与板厂沟通）。铺铜要用过孔「缝合」到地平面，避免孤立铜岛（它们是天线）；手工焊接的焊盘用热焊盘（花焊盘）连铜，否则焊不上。

## 八、可制造性（DFM）

- **丝印**：标位号、1 脚、极性，别压在焊盘上；字高线宽以板厂规格为准。
- **测试点**：3V3、GND、SWD、UART 的 TX / RX、BOOT0 放 1.0～1.5 mm 的测试焊盘或排针，调试和产线都用得上。
- **光学定位点（Fiducial）**：贴片板在装配面放至少 3 个直径约 1 mm 的铜点，周围留阻焊开窗。
- **拼板**：V-cut 或邮票孔，板边留工艺边（约 5 mm）；异形板要和板厂确认。
- **线宽线距、孔径、环宽**：用板厂的最小能力减去余量设计，别踩着极限，可减少良率问题。

## 例子：一块 STM32 最小系统的「发板前检查表」

1. 原理图：每个 VDD / VSS / VDDA / VREF+ 都接了；复位、BOOT0 有明确上下拉。
2. 封装：用 1:1 打印纸比对 MCU、USB 接口、晶振、LDO 的引脚与方向，尤其是 SOT-23 与二极管极性。
3. 去耦：每对电源引脚 100 nF，在 3 mm 内；每路电源 ≥ 4.7 µF 储能。
4. 晶振：负载电容按公式算过，靠近 MCU，下方无其他走线。
5. 回流：地平面无被割断的信号路径，换层处有缝合地过孔。
6. 载流：电源线按 0.5 mm 以上，大电流按 IPC 公式留 2 倍以上余量。
7. 电平：5 V 器件接 3.3 V MCU 输入时核对引脚是否 5 V 容忍（FT 脚），否则串分压或电平转换。
8. 启动与调试：SWD（PA13 / PA14）没被复用；BOOT0 / BOOT1 与外设网络不冲突，I2C 上拉 4.7 kΩ 已放。
9. 测试点与丝印：3V3、GND、SWD、UART 有点位；1 脚与极性清晰。
10. DRC 无错误，Gerber 用查看器检查一遍，再下单。

启动引脚的行为见 [STM32 启动流程与启动模式](#/stm32/startup)。

## 深化：为什么「去耦电容」越靠近越好、而不是「越多越好」

电容并不只是容量：一颗 100 nF 的 0603 电容自身有约 1 nH 的等效串联电感（ESL），自谐振频率 f = 1 / (2π√(LC)) = 1 / (2π√(1 nH × 100 nF)) ≈ **16 MHz**。超过自谐振频率后，电容表现为电感，不再起去耦作用；而 PCB 走线与过孔又额外增加电感，所以 **位置（回路电感）比容量更重要**，才有「先过电容再进引脚、过孔紧贴电容焊盘」的规则。并联不同容值（如 10 µF + 100 nF + 10 nF）会因反谐振出现尖峰，现代 MCU 板用「每对电源引脚一颗 100 nF + 每路一颗 4.7～10 µF」已足够，更多只是浪费面积。

## 常见坑

1. 封装镜像或引脚号错位，到货后才发现 USB 接口接反
2. I2C 没放上拉、复位引脚与 BOOT0 悬空
3. 5 V 器件直连 3.3 V MCU 非 5 V 容忍引脚，长期会损坏
4. 把 PB2 / BOOT1、PA13 / PA14 当普通 IO 用，下载或启动异常
5. 信号线跨过地平面的槽，EMC 测试超标且难以解释
6. 去耦电容放在板子另一侧或离引脚很远，仅图好看
7. 电源线按电流算极限线宽，压降和发热一起出问题
8. 没放测试点与光学定位点，调试和贴片都困难

## 自测题

> [!QUESTION] 为什么说高频信号的回流是「紧贴信号线下方」？地平面被割断会怎样？
> 高频电流选电感最小的路径，电感最小就是环路面积最小，即紧贴信号线下方的参考平面。地平面开槽后回流被迫绕行，环路面积和电感增大，辐射增强、串扰增加，EMC 测试容易超标。

> [!QUESTION] 按 IPC-2221，1 A、1 oz 铜、温升 10 ℃ 的外层走线最小多宽？实际画多宽？
> 公式 I = k·ΔT^0.44·A^0.725，k = 0.048，解得 A ≈ 16.3 mil²，除以铜厚 1.378 mil 得约 11.8 mil ≈ 0.30 mm。实际应按 0.5～1 mm 画并核对压降与发热，因为该公式只是估算（IPC-2152 更准确）。

> [!QUESTION] 去耦电容怎么放？为什么走线电感会影响去耦？
> 每对电源引脚一颗 100 nF，距离几毫米内，电源线先过电容再进引脚，GND 端用过孔就近接地平面。走线约 1 nH/mm，10 mm 就是约 10 nH，50 mA 在 2 ns 内变化会产生 ΔV = L·di/dt ≈ 0.25 V 的毛刺。

> [!QUESTION] 模拟地与数字地要不要分开割地？
> 一般不要手工割断地平面：整板保持连续的地，通过分区布局让数字回流不经过模拟区；只有器件手册明确要求（如 ADC 的 AGND / DGND 引脚）时才在芯片处单点连接；大电流回路用星形接地，单独粗线回到电源入口。

> [!QUESTION] 晶振要求负载电容 12 pF，杂散电容按 3 pF，C1、C2 取多少？
> C1 = C2 = 2 × (C_L − C_stray) = 2 × (12 − 3) = 18 pF，布局上让两颗电容靠近晶振并对称，最终以起振裕量与频率实测为准。
