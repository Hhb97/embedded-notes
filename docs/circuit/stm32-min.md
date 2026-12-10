---
level: 进阶
tags: [STM32, 最小系统, LDO, 去耦, BOOT0, SWD]
summary: STM32 最小系统与下载接口电路：3.3 V 供电、NRST 复位、BOOT0 启动配置和 SWD 调试连接。
---

# STM32 最小系统与下载电路

> [!ABSTRACT] 一句话版本
> - STM32 是 3.3 V 器件，5 V 信号必须经过电平转换才能进 GPIO。
> - BOOT0=0 从主 Flash 启动；BOOT0=1 进系统 bootloader，串口下载时要用到。
> - SWD 只需 SWDIO、SWCLK 与共地，但调试口被代码复用后会连不上。

## 一、供电与去耦

常见方案是 5 V 经 LDO（如 AMS1117-3.3）降到 3.3 V。LDO 输入输出都要加电容：

<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 1：3.3 V 供电、复位、BOOT0 与 SWD 接口">
<text class="ts" x="380" y="22" text-anchor="middle">电源先稳，再谈配置</text>
<rect class="c-ic" x="300" y="56" width="170" height="150" rx="8"/>
<text class="c-title" x="385" y="78" text-anchor="middle">STM32F103</text>
<line class="c-w" x1="280" y1="100" x2="300" y2="100"/>
<text class="c-val" x="308" y="104" text-anchor="start">NRST</text>
<line class="c-w" x1="280" y1="120" x2="300" y2="120"/>
<text class="c-val" x="308" y="124" text-anchor="start">BOOT0</text>
<line class="c-w" x1="280" y1="140" x2="300" y2="140"/>
<text class="c-val" x="308" y="144" text-anchor="start">VSSA</text>
<line class="c-w" x1="470" y1="160" x2="490" y2="160"/>
<text class="c-val" x="462" y="164" text-anchor="end">VDD</text>
<line class="c-w" x1="470" y1="180" x2="490" y2="180"/>
<text class="c-val" x="462" y="184" text-anchor="end">VDDA</text>
<line class="c-w" x1="470" y1="200" x2="490" y2="200"/>
<text class="c-val" x="462" y="204" text-anchor="end">PA13</text>
<line class="c-w" x1="470" y1="220" x2="490" y2="220"/>
<text class="c-val" x="462" y="224" text-anchor="end">PA14</text>
<line class="c-w" x1="560" y1="96" x2="560" y2="80"/>
<text class="c-val" x="560" y="76" text-anchor="middle">3V3</text>
<line class="c-w" x1="520" y1="96" x2="560" y2="96"/>
<line class="c-w" x1="560" y1="96" x2="560" y2="120"/>
<line class="c-w" x1="560" y1="132" x2="560" y2="156"/>
<line class="c-w" x1="548" y1="120" x2="572" y2="120"/>
<line class="c-w" x1="548" y1="132" x2="572" y2="132"/>
<text class="c-val" x="586" y="126" text-anchor="start">100 nF</text>
<line class="c-w" x1="560" y1="156" x2="560" y2="168"/>
<line class="c-w" x1="549" y1="168" x2="571" y2="168"/>
<line class="c-w" x1="553" y1="173" x2="567" y2="173"/>
<line class="c-w" x1="557" y1="178" x2="563" y2="178"/>
<line class="c-w" x1="520" y1="156" x2="560" y2="156"/>
<line class="c-w" x1="620" y1="96" x2="620" y2="120"/>
<line class="c-w" x1="620" y1="132" x2="620" y2="156"/>
<line class="c-w" x1="608" y1="120" x2="632" y2="120"/>
<line class="c-w" x1="608" y1="132" x2="632" y2="132"/>
<text class="c-val" x="646" y="126" text-anchor="start">10 uF</text>
<line class="c-w" x1="560" y1="96" x2="620" y2="96"/>
<line class="c-w" x1="560" y1="156" x2="620" y2="156"/>
<line class="c-w" x1="180" y1="96" x2="180" y2="108"/>
<line class="c-w" x1="180" y1="128" x2="180" y2="140"/>
<path class="c-sym" d="M 174 108 L 186 110.5 L 174 113 L 186 115.5 L 174 118 L 186 120.5 L 174 123 L 186 125.5 L 174 128"/>
<text class="c-val" x="214" y="118" text-anchor="start">R1 10 kΩ</text>
<line class="c-w" x1="180" y1="96" x2="180" y2="80"/>
<text class="c-val" x="180" y="76" text-anchor="middle">3V3</text>
<line class="c-w" x1="180" y1="140" x2="180" y2="158"/>
<line class="c-w" x1="180" y1="170" x2="180" y2="188"/>
<line class="c-w" x1="168" y1="158" x2="192" y2="158"/>
<line class="c-w" x1="168" y1="170" x2="192" y2="170"/>
<text class="c-val" x="206" y="164" text-anchor="start">C1 100 nF</text>
<line class="c-w" x1="180" y1="188" x2="180" y2="200"/>
<line class="c-w" x1="169" y1="200" x2="191" y2="200"/>
<line class="c-w" x1="173" y1="205" x2="187" y2="205"/>
<line class="c-w" x1="177" y1="210" x2="183" y2="210"/>
<line class="c-w" x1="180" y1="140" x2="300" y2="140"/>
<line class="c-w" x1="120" y1="176" x2="120" y2="188"/>
<line class="c-w" x1="120" y1="212" x2="120" y2="224"/>
<path class="c-sym" d="M 114 188 L 126 191 L 114 194 L 126 197 L 114 200 L 126 203 L 114 206 L 126 209 L 114 212"/>
<text class="c-val" x="154" y="200" text-anchor="start">R2 10 kΩ</text>
<line class="c-w" x1="120" y1="224" x2="120" y2="236"/>
<line class="c-w" x1="109" y1="236" x2="131" y2="236"/>
<line class="c-w" x1="113" y1="241" x2="127" y2="241"/>
<line class="c-w" x1="117" y1="246" x2="123" y2="246"/>
<line class="c-w" x1="120" y1="176" x2="300" y2="176"/>
<rect class="c-ic" x="620" y="176" width="100" height="60" rx="8"/>
<text class="c-title" x="670" y="198" text-anchor="middle">SWD</text>
<line class="c-w" x1="600" y1="220" x2="620" y2="220"/>
<text class="c-val" x="628" y="224" text-anchor="start">SWDIO</text>
<line class="c-w" x1="600" y1="240" x2="620" y2="240"/>
<text class="c-val" x="628" y="244" text-anchor="start">SWCLK</text>
<line class="c-w" x1="520" y1="176" x2="620" y2="196"/>
<line class="c-w" x1="520" y1="196" x2="620" y2="216"/>
<text class="ts" x="380" y="248" text-anchor="middle">NRST 上拉加电容 · BOOT0 下拉启动主 Flash</text>
</svg>
<figcaption>图 1：3.3 V 供电、复位、BOOT0 与 SWD 接口</figcaption>
</figure>

- 每个 VDD 引脚就近放 100 nF；
- 总电源入口放 10 μF；
- VDDA 若用于 ADC，建议通过磁珠或电阻隔离模拟电源。

## 二、NRST 与 BOOT0

NRST 内部已有上拉，外部常加 100 nF 到 GND 抗干扰；按键复位时把 NRST 接地即可。

BOOT0 必须通过 10 kΩ 下拉到 GND，才能正常从主 Flash 启动。若要串口下载：

1. BOOT0 置 1、BOOT1 置 0；
2. 复位进入系统 bootloader；
3. 下载完成后 BOOT0 回 0，再复位。

<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：BOOT 引脚决定的三种启动来源与串口下载流程">
<text class="th" x="380" y="30" text-anchor="middle">BOOT 引脚决定从哪取第一条指令</text>
<text class="ts" x="130" y="62" text-anchor="middle">BOOT0</text>
<text class="ts" x="230" y="62" text-anchor="middle">BOOT1</text>
<text class="ts" x="360" y="62" text-anchor="middle">从哪启动</text>
<rect class="b2" x="100" y="78" width="360" height="30" rx="7"/>
<text class="ts" x="130" y="93" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="230" y="93" text-anchor="middle" dominant-baseline="middle">×</text>
<text class="ts" x="360" y="93" text-anchor="middle" dominant-baseline="middle">主 Flash（正常运行）</text>
<rect class="b3" x="100" y="116" width="360" height="30" rx="7"/>
<text class="ts" x="130" y="131" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="230" y="131" text-anchor="middle" dominant-baseline="middle">0</text>
<text class="ts" x="360" y="131" text-anchor="middle" dominant-baseline="middle">系统存储器（串口下载）</text>
<rect class="b1" x="100" y="154" width="360" height="30" rx="7"/>
<text class="ts" x="130" y="169" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="230" y="169" text-anchor="middle" dominant-baseline="middle">1</text>
<text class="ts" x="360" y="169" text-anchor="middle" dominant-baseline="middle">内置 SRAM（调试用）</text>
<rect class="b1" x="500" y="78" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="93" text-anchor="middle" dominant-baseline="middle">① BOOT0 置 1</text>
<line class="la" x1="610" y1="108" x2="610" y2="120" marker-end="url(#arr-a)"/>
<rect class="b1" x="500" y="122" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="137" text-anchor="middle" dominant-baseline="middle">② 复位，进 bootloader</text>
<line class="la" x1="610" y1="152" x2="610" y2="164" marker-end="url(#arr-a)"/>
<rect class="b1" x="500" y="166" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="181" text-anchor="middle" dominant-baseline="middle">③ 串口下载固件</text>
<line class="la" x1="610" y1="196" x2="610" y2="208" marker-end="url(#arr-a)"/>
<rect class="b2" x="500" y="210" width="220" height="30" rx="7"/>
<text class="ts" x="610" y="225" text-anchor="middle" dominant-baseline="middle">④ BOOT0 回 0，再复位</text>
<rect class="bg" x="40" y="254" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">BOOT0 必须下拉到 GND，悬空时它会随机——表现就是「有时上电不启动」</text>
<text class="ts" x="380" y="290" text-anchor="middle" dominant-baseline="middle">开发板常做成跳线或按键；量产板直接下拉，少一个出错的地方</text>
</svg>
<figcaption>图 2：左边是三种启动来源，右边是串口下载的四步。忘了第 ④ 步，下次上电还会进 bootloader</figcaption>
</figure>

BOOT 引脚在**复位释放的那一刻**被采样，之后就不再起作用。所以改了 BOOT0 必须复位才生效，这也是上面第 2 步和第 4 步都要复位的原因。忘了第 4 步的后果很典型：程序下载成功了，但一断电重上电又进了 bootloader，看起来像「固件没烧进去」。

> [!CAUTION] BOOT0 千万不要悬空
> 它是纯输入、内部没有上下拉。悬空时电平由周围的干扰决定，> 现象是**有时上电正常、有时进 bootloader 一动不动**，而且换个环境还会变。> 必须用 10 kΩ 下拉到 GND。这是 STM32 自制板最高频的翻车点之一。

NRST 这边相对宽容：内部已有上拉，外部只要一个 100 nF 到 GND 抗干扰即可，按键复位就是把 NRST 对地短一下。**不要在 NRST 上接太大的电容**（比如 10 µF），那会让复位释放得太慢，调试器连接时可能因为复位时间过长而握手失败。

## 三、SWD 接口

SWD 只需要 SWDIO、SWCLK、GND，通常还要接 3.3 V 给调试器参考电平。

> [!CAUTION] 别把 SWD 引脚复用掉
> PA13/PA14 默认用于 SWD。若在代码里把它们设成普通 GPIO，调试器会连不上芯片。确实要用时，先预留“按住按键再上电”的恢复路径。

## 四、电平兼容

STM32 多数引脚可容忍 5 V（需查具体型号数据手册），但 ADC 引脚绝对不允许超过 VDDA。

与 5 V 器件通信时：

- 串口输入串 1 kΩ 电阻限流；
- I2C 上拉到 3.3 V 而非 5 V；
- 电平转换可用专用芯片或简单的 MOS 电路。

## 例子：用串口下载程序

按 BOOT0 键并保持，再按复位键松开，芯片进入系统 bootloader：

```text
1. BOOT0 = 1，BOOT1 = 0
2. 复位 → 从系统存储器启动
3. 串口工具发送握手字节 0x7F，应收到 0x79（ACK）
4. 下载完成后把 BOOT0 拉回 0，再复位
```

如果一直收不到 ACK，先查串口电平是否为 3.3 V TTL、TX/RX 是否交叉、BOOT0 是否真的为高。

## 深化：BOOT 引脚别悬空

- BOOT0 悬空时启动模式不确定，表现为“有时能下载有时不能”。
- 串口下载完忘记把 BOOT0 拉回 0，程序永远不会自动运行。
- SWD 下载不需要改 BOOT0，这是它比串口下载省事的地方。

> [!TIP] 先量 3.3 V 再谈通信
> 电源纹波大时，ADC 读数和串口通信都会出现难以解释的偶发错误。

## 进阶：VDDA 隔离与 ADC 精度

VDDA 给 ADC 和 PLL 供电，数字部分的开关噪声会通过电源耦合进来。进阶做法：

```text
3V3 → 磁珠或 10 Ω 电阻 → VDDA
VDDA 就近放 1 μF + 100 nF
VSSA 单点接到 GND 平面
```

若仍达不到精度，可用外部基准源接 VREF+，并在软件里周期测量内部参考通道反推 VDDA。PCB 上让模拟信号远离数字高速线，晶振下方禁止走线。

SWD 接口建议预留 4 针排针与复位脚；产品量产时可通过选项字节禁用调试口，防止固件被读出。

## 常见坑

1. 5 V 直接进 ADC 引脚
2. BOOT0 悬空
3. SWD 引脚被复用为 GPIO
4. 每个 VDD 没有就近去耦
5. I2C 上拉到 5 V

## 自测题


> [!QUESTION] STM32 的供电电压是多少？
> 常见 STM32 为 3.3 V；5 V 信号需电平转换，ADC 引脚不能超过 VDDA。

> [!QUESTION] BOOT0=0 与 BOOT0=1 分别从哪里启动？
> BOOT0=0 从主 Flash 启动；BOOT0=1（配合 BOOT1=0）进入系统 bootloader，可用串口下载。

> [!QUESTION] SWD 接口最少需要哪几根线？
> SWDIO、SWCLK 与 GND；通常还要接 3.3 V 作为调试器电平参考。

> [!QUESTION] 为什么每个 VDD 引脚都要就近放 100 nF？
> 提供本地电荷池、抑制芯片翻转时的电源跌落；走线越短效果越好。
