---
level: 进阶
tags: [滤波, 标定, 定点运算, 传感器, 卡尔曼]
summary: 噪声类型、滑动平均 / 中值 / IIR 滤波、两点标定与查表插值、Q 格式定点运算、一维卡尔曼入门，附滤波器选型对比。
---

# 传感器数据处理：滤波、标定与定点运算

> [!ABSTRACT] 一句话版本
> - 先看清噪声是哪一种（白噪声、尖峰、漂移、50 Hz 工频），再选滤波器：尖峰用中值，白噪声用平均或 IIR，两者常常串联。
> - 滤波换来的是延迟；标定修正的是偏移和增益；定点运算让没有 FPU 的芯片也跑得动。
> - 一阶 IIR `y += (x - y) >> k` 只要 1 个变量、1 次移位，是 MCU 上性价比最高的低通。

## 一、噪声与量化：先弄清要滤什么

12 位 ADC、3.3 V 参考时 1 LSB = 3.3 V / 4096 ≈ 0.806 mV（换算细节见 [ADC 与 DMA 采样](#/periph/adc-dma)）。码值在 ±1～2 LSB 内跳是量化加电路噪声，正常；跳几十个 LSB 就该查电路（[传感器接口与保护电路](#/circuit/sensor-interface)）。

| 类型 | 现象与来源 | 对策 |
| --- | --- | --- |
| 白噪声 | 围绕真值随机抖动（热噪声、量化、参考纹波） | 平均、IIR、过采样 |
| 尖峰 / 野值 | 偶尔一个点飞出很远（干扰、接触不良、误码） | 中值、限幅 |
| 漂移 | 缓慢单向偏移（温漂、老化、电池电压下降） | 标定、温度补偿 |
| 50 Hz 工频 | 读数周期性摆动（市电耦合到高阻节点） | 采样窗取 20 ms 整数倍、硬件滤波 |

<figure class="fig">
<svg viewBox="0 0 760 270" class="dg" role="img" aria-label="图 1：原始 ADC 序列与中值加 IIR 滤波后的输出对比">
<text class="ts" x="60" y="20" text-anchor="start">同一路 ADC：中值（3 点）+ 一阶 IIR（α = 0.4）处理前后</text>
<line class="l" x1="60" y1="40" x2="60" y2="236"/>
<line class="l" x1="60" y1="236" x2="710" y2="236"/>
<line class="ld" x1="60" y1="203" x2="700" y2="203"/>
<line class="ld" x1="60" y1="142" x2="700" y2="142"/>
<text class="ts" x="54" y="203" text-anchor="end" dominant-baseline="middle">2100</text>
<text class="ts" x="54" y="142" text-anchor="end" dominant-baseline="middle">2600</text>
<text class="ts" x="710" y="252" text-anchor="end">采样点 n</text>
<line class="l" x1="80" y1="200" x2="130" y2="210"/>
<line class="l" x1="130" y1="210" x2="180" y2="196"/>
<line class="l" x1="180" y1="196" x2="230" y2="86"/>
<line class="l" x1="230" y1="86" x2="280" y2="198"/>
<line class="l" x1="280" y1="198" x2="330" y2="212"/>
<line class="l" x1="330" y1="212" x2="380" y2="200"/>
<line class="l" x1="380" y1="200" x2="430" y2="144"/>
<line class="l" x1="430" y1="144" x2="480" y2="142"/>
<line class="l" x1="480" y1="142" x2="530" y2="135"/>
<line class="l" x1="530" y1="135" x2="580" y2="147"/>
<line class="l" x1="580" y1="147" x2="630" y2="137"/>
<line class="l" x1="630" y1="137" x2="680" y2="149"/>
<line class="la" x1="80" y1="200" x2="130" y2="200"/>
<line class="la" x1="130" y1="200" x2="180" y2="199"/>
<line class="la" x1="180" y1="199" x2="230" y2="198"/>
<line class="la" x1="230" y1="198" x2="280" y2="198"/>
<line class="la" x1="280" y1="198" x2="330" y2="199"/>
<line class="la" x1="330" y1="199" x2="380" y2="199"/>
<line class="la" x1="380" y1="199" x2="430" y2="177"/>
<line class="la" x1="430" y1="177" x2="480" y2="163"/>
<line class="la" x1="480" y1="163" x2="530" y2="155"/>
<line class="la" x1="530" y1="155" x2="580" y2="148"/>
<line class="la" x1="580" y1="148" x2="630" y2="148"/>
<line class="la" x1="630" y1="148" x2="680" y2="148"/>
<text class="ts" x="230" y="74" text-anchor="middle">尖峰 3050</text>
<text class="ts" x="280" y="104" text-anchor="start">中值把尖峰整个吃掉</text>
<text class="ts" x="440" y="116" text-anchor="start">阶跃 2100 → 2600，输出约 4 点后基本跟上</text>
<line class="l" x1="190" y1="256" x2="220" y2="256"/>
<text class="ts" x="228" y="256" text-anchor="start" dominant-baseline="middle">原始采样</text>
<line class="la" x1="330" y1="256" x2="360" y2="256"/>
<text class="ts" x="368" y="256" text-anchor="start" dominant-baseline="middle">滤波输出（有滞后）</text>
</svg>
<figcaption>图 1：尖峰被中值滤波去掉，白噪声被 IIR 抹平，代价是阶跃之后输出要几个点才跟上</figcaption>
</figure>

## 二、滑动平均与中值滤波

**滑动平均**取最近 N 个样本的平均。白噪声标准差降为原来的 1/√N（N = 16 时降到 1/4）；延迟为 (N − 1) / 2 个采样周期。每次重新求和是 O(N)，正确做法是环形缓冲加累加和：加新值、减最旧值，O(1)。

累加和的类型要算：12 位码值 × N = 16 最大 4095 × 16 = 65520，刚好不溢出 `uint16_t`；N = 32 就是 131040，必须 `uint32_t`。

```c
#define N 16                       // 取 2 的幂，除法变移位
static uint16_t buf[N], idx;
static uint32_t sum;               // 上电时 buf 与 sum 都为 0，前 N 点偏低
uint16_t ma_update(uint16_t x) {
    sum = sum + x - buf[idx];      // 先加后减；写成 sum += x - buf[idx] 在 16 位 int 的 C51 上会错
    buf[idx] = x;
    idx = (idx + 1) & (N - 1);
    return (uint16_t)(sum >> 4);   // ÷16
}
static uint16_t med3(uint16_t a, uint16_t b, uint16_t c) {
    uint16_t t;
    if (a > b) { t = a; a = b; b = t; }   // 保证 a <= b
    if (b > c) b = c;                      // b = min(b, c)
    return a > b ? a : b;                  // 中值 = max(a, min(b, c))
}
```

**中值滤波**取最近 3 或 5 个样本的中间值，专治孤立尖峰：序列 100, 101, 900, 102, 100 经 3 点中值得 101, 102, 102，900 直接消失；平均则会把它摊成 (900 − 100) / 3 ≈ 267 的凸起。中值不平滑白噪声，所以常见做法是**先中值去尖峰，再平均或 IIR 平滑**。

> [!WARNING] 平均对尖峰不友好
> 950 LSB 的尖峰进 N = 16 的滑动平均，输出抬高约 59 LSB 并持续 16 个点；进 α = 1/8 的 IIR 先抬高约 119 LSB，再指数衰减。

## 三、一阶 IIR 低通

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：滑动平均、中值与 IIR 三种滤波器的结构框图">
<text class="tb" x="20" y="20" text-anchor="start">① 滑动平均：加新减旧，不重复求和</text>
<line class="l" x1="28" y1="52" x2="120" y2="52" marker-end="url(#arr)"/>
<text class="ts" x="74" y="42" text-anchor="middle">x(n)</text>
<rect class="b1" x="120" y="32" width="130" height="40" rx="8"/>
<text class="ts" x="185" y="52" text-anchor="middle" dominant-baseline="middle">环形缓冲 N 格</text>
<line class="l" x1="250" y1="52" x2="300" y2="52" marker-end="url(#arr)"/>
<rect class="b3" x="300" y="32" width="190" height="40" rx="8"/>
<text class="ts" x="395" y="52" text-anchor="middle" dominant-baseline="middle">sum = sum + x − 最旧值</text>
<line class="l" x1="490" y1="52" x2="540" y2="52" marker-end="url(#arr)"/>
<rect class="b2" x="540" y="32" width="130" height="40" rx="8"/>
<text class="ts" x="605" y="52" text-anchor="middle" dominant-baseline="middle">÷ N 或 &gt;&gt; m</text>
<line class="l" x1="670" y1="52" x2="722" y2="52" marker-end="url(#arr)"/>
<text class="ts" x="738" y="52" text-anchor="middle" dominant-baseline="middle">y</text>
<text class="tb" x="20" y="102" text-anchor="start">② 中值（3 点）：排序后取中间那个</text>
<rect class="b1" x="120" y="114" width="190" height="40" rx="8"/>
<text class="ts" x="215" y="134" text-anchor="middle" dominant-baseline="middle">窗口：最近 3 个样本</text>
<line class="l" x1="310" y1="134" x2="360" y2="134" marker-end="url(#arr)"/>
<rect class="b3" x="360" y="114" width="170" height="40" rx="8"/>
<text class="ts" x="445" y="134" text-anchor="middle" dominant-baseline="middle">排序，取中间值</text>
<line class="l" x1="530" y1="134" x2="610" y2="134" marker-end="url(#arr)"/>
<text class="ts" x="628" y="134" text-anchor="middle" dominant-baseline="middle">y</text>
<text class="tb" x="20" y="196" text-anchor="start">③ 一阶 IIR：只存 1 个变量 y，每次把误差的 1/2^k 加回去</text>
<line class="l" x1="28" y1="228" x2="120" y2="228" marker-end="url(#arr)"/>
<text class="ts" x="74" y="218" text-anchor="middle">x(n)</text>
<rect class="b5" x="120" y="208" width="100" height="40" rx="8"/>
<text class="ts" x="170" y="228" text-anchor="middle" dominant-baseline="middle">e = x − y</text>
<line class="l" x1="220" y1="228" x2="270" y2="228" marker-end="url(#arr)"/>
<rect class="b3" x="270" y="208" width="130" height="40" rx="8"/>
<text class="ts" x="335" y="228" text-anchor="middle" dominant-baseline="middle">e &gt;&gt; k（× α）</text>
<line class="l" x1="400" y1="228" x2="450" y2="228" marker-end="url(#arr)"/>
<rect class="b2" x="450" y="208" width="110" height="40" rx="8"/>
<text class="ts" x="505" y="228" text-anchor="middle" dominant-baseline="middle">y 加上修正</text>
<line class="l" x1="560" y1="228" x2="640" y2="228" marker-end="url(#arr)"/>
<circle class="bf" cx="600" cy="228" r="3"/>
<text class="ts" x="656" y="228" text-anchor="middle" dominant-baseline="middle">y</text>
<line class="ld" x1="600" y1="228" x2="600" y2="272"/>
<line class="ld" x1="600" y1="272" x2="170" y2="272"/>
<line class="ld" x1="170" y1="272" x2="170" y2="248" marker-end="url(#arr)"/>
<text class="ts" x="385" y="264" text-anchor="middle">反馈：上一次的 y</text>
</svg>
<figcaption>图 2：三种滤波器的数据流；IIR 靠反馈把「历史」压缩进一个变量，所以几乎不占内存</figcaption>
</figure>

浮点形式 `y += (x - y) * α`，0 < α < 1；α 取 1 / 2^k 时就是整数移位 `y += (x - y) >> k`。采样周期 Ts 下：时间常数 τ ≈ Ts / α，截止频率 fc ≈ α / (2π·Ts)（α 较小时成立）。

数值：Ts = 10 ms、k = 3 → α = 1/8，τ ≈ 80 ms（精确值 −Ts / ln(1 − α) ≈ 75 ms），fc ≈ 0.125 / (2π × 0.01) ≈ 2 Hz。阶跃响应经过 n 个点达到 1 − (7/8)ⁿ：n = 8 时 65.6%，约 7.5 点到 63.2%。Ts = 10 ms 时 50 Hz 恰在奈奎斯特频率，增益 α / (2 − α) ≈ 0.067（约 −23 dB）。

**直接写 `(x - y) >> k` 有两个陷阱**：一是负数右移在 C 里是实现定义的行为（常见编译器为算术移位，向负无穷取整）；二是 |x − y| < 2^k 时正差值被截成 0，输出停在真值下方最多 2^k − 1 个 LSB 处。办法是让累加器保存放大 2^k 倍的值：

```c
#define K 3                          // α = 1/8；K ≥ 4 时 12 位数据要用 uint32_t
static uint32_t acc;
uint16_t iir_update(uint16_t x) {
    acc += x;  acc -= acc >> K;      // acc 约等于 y·2^K，等价于 y += (x - y)/2^K
    return (uint16_t)(acc >> K);     // 误差最终能收敛到 0，不会停在差几个 LSB 处
}
```

**限幅 + 递归**：|x − y_prev| > 门限就丢弃 x，否则进 IIR，能挡孤立野值；但真阶跃超过门限会被一直拒绝，所以要加计数器：连续 M 次超限就认为是真变化，直接接受。

## 四、消抖、迟滞与过采样

- **按键消抖**：触点抖动通常几 ms 到十几 ms（以实测为准）。每 10 ms 采样，连续 3 次一致才确认（30 ms），别在按下瞬间 `delay_ms(20)` 堵死主循环。
- **迟滞（软件施密特）**：用两个阈值，上升过 T_hi 才置位，下降过 T_lo 才复位。温控例：低于 24.0 °C 开加热、高于 25.0 °C 关；只设 24.5 °C 一个门限，±0.3 °C 的噪声会让继电器反复吸合。
- **过采样**：每多 1 位有效分辨率需要 4 倍样本。16 次累加得 16 位和，右移 2 位得 14 位结果（+2 位，噪声降到 1/√16 = 1/4）。前提是输入噪声至少约 1 LSB：噪声远小于 1 LSB 时 16 次读到同一个码，平均不增加信息（必要时人为叠加抖动）。它只降随机噪声，不改善增益误差和非线性。

## 五、标定：偏移、增益与存储

| 方法 | 修正什么 | 适用 | 代价 |
| --- | --- | --- | --- |
| 一点（偏移）| 零点偏差：y = x − x0 | 增益稳定，只有零漂 | 1 个参考点；斜率误差原样保留 |
| 两点线性 | 偏移 + 增益：y = k·x + b | 线性传感器、小范围 | 2 个参考点，参数 k、b |
| 查表 + 插值 | 非线性（NTC、热电偶） | 曲线已知或多点标定 | Flash 放表，要选插值间隔 |

<figure class="fig">
<svg viewBox="0 0 760 270" class="dg" role="img" aria-label="图 3：两点标定：由两个参考点确定直线 k 与 b">
<text class="ts" x="96" y="26" text-anchor="start">温度 T / °C</text>
<line class="l" x1="90" y1="36" x2="90" y2="230"/>
<line class="l" x1="90" y1="230" x2="720" y2="230"/>
<text class="ts" x="720" y="248" text-anchor="end">ADC 码值</text>
<line class="ld" x1="90" y1="170" x2="252" y2="170"/>
<line class="ld" x1="90" y1="70" x2="566" y2="70"/>
<line class="ld" x1="252" y1="170" x2="252" y2="230"/>
<line class="ld" x1="566" y1="70" x2="566" y2="230"/>
<text class="ts" x="84" y="170" text-anchor="end" dominant-baseline="middle">0</text>
<text class="ts" x="84" y="70" text-anchor="end" dominant-baseline="middle">100</text>
<text class="ts" x="252" y="244" text-anchor="middle">812</text>
<text class="ts" x="566" y="244" text-anchor="middle">2380</text>
<line class="la" x1="90" y1="222" x2="610" y2="56"/>
<circle class="bf" cx="90" cy="222" r="3"/>
<text class="ts" x="84" y="222" text-anchor="end" dominant-baseline="middle">b</text>
<circle class="bf" cx="252" cy="170" r="5"/>
<circle class="bf" cx="566" cy="70" r="5"/>
<text class="ts" x="262" y="190" text-anchor="start">(812, 0 °C)</text>
<text class="ts" x="556" y="52" text-anchor="end">(2380, 100 °C)</text>
<rect class="bg" x="110" y="40" width="280" height="76" rx="8"/>
<text class="ts" x="122" y="58" text-anchor="start">k = 100 / 1568 = 0.06378 °C/LSB</text>
<text class="ts" x="122" y="78" text-anchor="start">b = 0 − k × 812 = −51.79 °C</text>
<text class="ta" x="122" y="100" text-anchor="start">T = k × 码值 + b</text>
</svg>
<figcaption>图 3：两个参考点定一条直线：k 是斜率（增益），b 是码值为 0 处的截距（偏移）</figcaption>
</figure>

校准参数存进 Flash / EEPROM 并带 CRC（见 [Flash、EEPROM 与数据存储](#/periph/storage)）：结构体放 magic、x1、x2、y1、y2、CRC16。上电校验失败就回退到出厂默认值并置故障标志；重要参数写两份互为备份。

**查表 + 线性插值**适合 NTC 这类强非线性器件。10 kΩ 上拉、NTC 接地、B = 3950、12 位 ADC 时，按 B 公式算出的示意码值为：0 °C → 3156，20 °C → 2278，40 °C → 1419，60 °C → 815，80 °C → 462，100 °C → 267（实际以所用 NTC 手册的 R–T 表为准）。

读到 1800，落在 20 °C（2278）和 40 °C（1419）之间：T = 20 + (2278 − 1800) / (2278 − 1419) × 20 = 20 + 478 / 859 × 20 ≈ 31.1 °C。用 B 公式反算真值约 30.6 °C，误差约 0.5 °C，说明 20 °C 间隔对弯得厉害的区段偏稀，加密表项即可。查表只有比较和整数乘除；无 FPU 的芯片上直接算 `log()` 要调软件库，慢得多。

## 六、定点运算：没有 FPU 怎么算小数

Cortex-M0 / M3 没有 FPU，`float` 的每次加乘都会变成对编译器软浮点库的函数调用，周期数以几十到上百计（以所用编译器和内核手册为准），而整数乘法在 M3 上是单周期；8051 更慢。带单精度硬件 FPU 的 Cortex-M4F / M7 上 `float` 才便宜，`double` 仍可能是软件实现。

**整数缩放**是最简单的定点：温度存成 0.01 °C 的 `int16_t`，25.37 °C 存 2537，范围 ±327.67 °C 足够；湿度存成 0.01 %RH 的 `uint16_t`。显示时 `t / 100` 取整数部分，`t % 100` 取小数。

**Q 格式**：Q15 把 16 位有符号数解释为 value / 2^15，范围 [−1, 1)；Q8.8 是 value / 256。乘法先扩到 32 位，相乘后右移补偿小数位，再饱和：

```c
typedef int16_t q15_t;
static q15_t q15_mul(q15_t a, q15_t b) {
    int32_t p = (int32_t)a * b;           // Q30，必须先扩到 32 位，否则溢出
    p = (p + (1L << 14)) >> 15;           // 加 0.5 LSB 四舍五入后回到 Q15
    if (p > 32767)  p = 32767;            // 饱和：(−1)×(−1) = +1 在 Q15 中放不下
    if (p < -32768) p = -32768;
    return (q15_t)p;
}
```

验算：0.5 × 0.25 = 16384 × 8192 = 134217728，右移 15 位得 4096 = 0.125。Q8.8 的 1.5 × 2.25：384 × 576 = 221184，右移 8 位得 864 = 3.375。加法不用移位但要防溢出；乘法中间结果必须用更宽的类型（见 [嵌入式 C 的陷阱](#/advanced/c-ub)）。

## 例子：从 ADC 读数到 0.01 °C

沿用图 3：某线性化后的温度通道，0 °C 参考点读到 812，100 °C 参考点读到 2380。

```text
k = (100 − 0) / (2380 − 812) = 100 / 1568 = 0.063776 °C/LSB
b = 0 − 0.063776 × 812 = −51.786 °C        校验：0.063776 × 2380 − 51.786 = 100.000
整数形式（0.01 °C）：T = (code − 812) × 10000 / 1568
  code = 1596 → 784 × 10000 / 1568 = 5000  → 50.00 °C（正好是两点中点）
  code = 1000 → 188 × 10000 / 1568 = 1198  → 11.98 °C（截断）
```

分子最大约 3.3 × 10^7，超出 16 位，必须 `int32_t`。分辨率 0.064 °C/LSB，显示到 0.1 °C 就够。码值 ±3 LSB 噪声对应 ±0.19 °C，N = 16 平均后降到约 1/4，≈ ±0.05 °C。推荐顺序：**中值去尖峰 → 平均 / IIR 平滑 → 换算到 0.01 °C → 迟滞比较**。

## 深化：一维卡尔曼滤波的直觉

卡尔曼把「模型预测」与「测量」按可信度加权。标量版本假设被测量基本不变，每步分两段：预测（不确定度 P 增加过程噪声 Q）；校正（增益 K = P / (P + R)，R 是测量噪声方差，新估计 = 旧估计 + K × (测量 − 旧估计)，再让 P 缩小）。

```c
typedef struct { float x, P, Q, R; } kf1_t;      // 无 FPU 时改为 Q15 或整数
float kf1_update(kf1_t *f, float z) {
    f->P += f->Q;                      // 预测：状态不变，不确定度变大
    float K = f->P / (f->P + f->R);    // 增益 0..1
    f->x += K * (z - f->x);            // 校正
    f->P *= (1.0f - K);
    return f->x;
}
```

取 R = 4、Q = 0.01、P 初值 1：K 依次为 0.202、0.170、0.147，……，稳态 K ≈ 0.049，相当于 α ≈ 1/20 的 IIR；区别是**起步时 K 大、收敛快，之后自动变小**。调参：R 调大 → K 小 → 更平滑更迟钝；Q 调大 → K 大 → 更跟手。变化慢、噪声平稳时调好的 IIR 往往够用；要融合多传感器或带模型（位置 + 速度）时才值得上完整卡尔曼。

## 滤波器选型对比

| 滤波器 | 延迟 | 内存 | 抑制尖峰 | CPU 开销 |
| --- | --- | --- | --- | --- |
| 滑动平均 N = 16 | 7.5 点 | N 个样本 + sum | 差（摊成 1/N 的台阶） | 低，O(1) |
| 中值 3 / 5 点 | 1 / 2 点 | 3 / 5 个样本 | 很好（孤立尖峰） | 低到中，几次比较 |
| 一阶 IIR α = 1/8 | 低频约 7 点 | 1 个变量 | 差（指数拖尾） | 最低，移位加减 |
| 限幅 + IIR | 同 IIR | 1～2 个变量 | 好（孤立野值） | 低 |
| 一维卡尔曼 | 随 Q / R | 2～3 个变量 | 中 | 中，含一次除法 |

结论：默认选 **中值 3 点 + IIR（k = 2～4）**，几行整数代码覆盖尖峰与白噪声；要抑制 50 Hz 就让采样窗等于 20 ms 的整数倍（如 1 kHz 采样、N = 20）；要更高分辨率才上过采样。α = 1/8 的 IIR 与 N = 15 的滑动平均抑制白噪声的能力相当（方差比 α / (2 − α) = 1/15），却只占 1 个变量。

## 常见坑

1. C51 上写 `sum += x - buf[idx]`：16 位 `int` 里的差值先回绕再扩展，累加和会错；写成 `sum + x - buf[idx]`。
2. `y += (x - y) >> k` 不放大累加器，输出停在真值下方几个 LSB。
3. 滑动平均直接吃带尖峰的数据，一个野值污染 N 个点；应先中值。
4. 改了采样周期 Ts 却没重算 IIR 的 τ = Ts / α。
5. 校准参数没有 CRC，Flash 写到一半断电后用一组乱系数。
6. 过采样用在噪声远小于 1 LSB 的信号上，没有任何收益。

## 自测题

> [!QUESTION] Ts = 10 ms、k = 3 的 IIR，时间常数和截止频率各是多少？
> α = 1/8，τ ≈ Ts / α = 80 ms（精确值约 75 ms），fc ≈ α / (2π·Ts) ≈ 2 Hz；阶跃响应 8 个点后约 65.6%。

> [!QUESTION] 为什么 12 位数据、16 点滑动平均的累加和用 `uint16_t` 刚好够，32 点就不行？
> 12 位最大 4095，× 16 = 65520 ≤ 65535，不溢出；× 32 = 131040 > 65535，必须 `uint32_t`。

> [!QUESTION] 0 °C 读到 812、100 °C 读到 2380，读到 1596 时是多少度？
> k = 100 / 1568 ≈ 0.06378，b ≈ −51.79；T = 0.06378 × 1596 − 51.79 ≈ 50.0 °C（整数式 (1596 − 812) × 10000 / 1568 = 5000，即 50.00 °C）。

> [!QUESTION] 想从 12 位 ADC 得到约 14 位分辨率，需要多少次采样、怎么处理、有什么前提？
> 每多 1 位要 4 倍样本，+2 位需 4² = 16 次采样，累加后右移 2 位；前提是输入噪声不小于约 1 LSB，否则 16 次读数相同，平均无意义。过采样也不改善非线性误差。
