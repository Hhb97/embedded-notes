---
level: 基础
tags: [STM32, 定时器, PWM, 输入捕获, ARR, PSC]
summary: STM32 定时器：预分频与自动重装载决定频率，PWM 比较值决定占空比，输入捕获用时间戳测周期。
---

# 定时器：PWM 与输入捕获

> [!ABSTRACT] 一句话版本
> - 定时器频率 = 定时器时钟 / (PSC+1) / (ARR+1)；占空比 = CCR / (ARR+1)。
> - PWM 模式 1 与模式 2 的有效电平相反，配置错误会看到“反相”的波形。
> - 输入捕获记录边沿时刻，两次捕获之差就是周期，避免在主循环里轮询。

## 一、先算频率再写代码

假设定时器时钟 72 MHz，想要 1 kHz PWM：

- 取 PSC = 72 - 1，得到计数时钟 1 MHz；
- ARR = 1000 - 1，得到 PWM 频率 1 kHz；
- 50% 占空比时 CCR = 500。

> [!CAUTION] 记得 APB 倍频
> 若 APB 预分频不为 1，定时器时钟是 APB 时钟的 2 倍。算出来差一倍时先查这里。

<figure class="fig">
<svg viewBox="0 0 760 360" class="dg" role="img" aria-label="图 2：计数器锯齿与 ARR、CCR 共同决定的 PWM 波形">
<text class="th" x="380" y="30" text-anchor="middle">ARR 定周期，CCR 定占空比</text>
<text class="ts" x="40" y="145" dominant-baseline="middle">计数器</text>
<line class="ld" x1="130" y1="90" x2="620" y2="90"/>
<text class="ta" x="628" y="90" dominant-baseline="middle">ARR = 999</text>
<line class="ld" x1="130" y1="145" x2="620" y2="145"/>
<text class="ta" x="628" y="145" dominant-baseline="middle">CCR = 500</text>
<line class="l" x1="140" y1="200" x2="300" y2="90"/>
<line class="ld" x1="300" y1="90" x2="300" y2="200"/>
<line class="l" x1="300" y1="200" x2="460" y2="90"/>
<line class="ld" x1="460" y1="90" x2="460" y2="200"/>
<line class="l" x1="460" y1="200" x2="620" y2="90"/>
<circle class="bf" cx="220" cy="145" r="4"/>
<circle class="bf" cx="380" cy="145" r="4"/>
<circle class="bf" cx="540" cy="145" r="4"/>
<line class="la" x1="140" y1="212" x2="300" y2="212"/>
<text class="ts" x="220" y="228" text-anchor="middle">一个周期 = (ARR+1) 个计数</text>
<text class="ts" x="40" y="260" dominant-baseline="middle">PWM 输出</text>
<line class="l" x1="140" y1="240" x2="220" y2="240"/>
<line class="l" x1="220" y1="240" x2="220" y2="280"/>
<line class="l" x1="220" y1="280" x2="300" y2="280"/>
<line class="l" x1="300" y1="280" x2="300" y2="240"/>
<line class="l" x1="300" y1="240" x2="380" y2="240"/>
<line class="l" x1="380" y1="240" x2="380" y2="280"/>
<line class="l" x1="380" y1="280" x2="460" y2="280"/>
<line class="l" x1="460" y1="280" x2="460" y2="240"/>
<line class="l" x1="460" y1="240" x2="540" y2="240"/>
<line class="l" x1="540" y1="240" x2="540" y2="280"/>
<line class="l" x1="540" y1="280" x2="620" y2="280"/>
<text class="ts" x="628" y="260" dominant-baseline="middle">50% 占空比</text>
<rect class="bg" x="40" y="294" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="312" text-anchor="middle" dominant-baseline="middle">计数器从 0 数到 ARR 再归零，CCR 就是输出翻转的那个刻度</text>
<text class="ts" x="380" y="330" text-anchor="middle" dominant-baseline="middle">改 CCR 只动占空比，改 ARR 会同时改掉频率和占空比——调亮度时别动 ARR</text>
</svg>
<figcaption>图 2：三个实心点是输出翻转的时刻。把 CCR 想成「锯齿上的一条横线」就不会记混</figcaption>
</figure>

把 CCR 想成「画在锯齿上的一条横线」，三个寄存器的分工就清楚了：

- **PSC** 决定锯齿爬升的快慢（计数时钟 = 定时器时钟 / (PSC+1)）；
- **ARR** 决定锯齿的高度，也就是一个周期有多少个计数；
- **CCR** 是那条横线的高度，计数器穿过它的时候输出翻转。

由此可得两条实用结论。**调占空比只改 CCR**——改 ARR 会同时改掉频率，调 LED 亮度时动 ARR 会让 PWM 频率跟着变，低到一定程度就看得见闪。**分辨率由 ARR 决定**：ARR=999 时有 1000 级，ARR=99 时只有 100 级，所以想要细腻的调光，宁可 PSC 小一点、ARR 大一点。

两个约束一起看：`PWM 频率 = 定时器时钟 / ((PSC+1) × (ARR+1))`。频率定死之后，PSC 和 ARR 是此消彼长的——**在频率允许的范围内，把 ARR 取到最大，分辨率就最高**。72 MHz 下做 1 kHz PWM，PSC=0、ARR=71999 能给到 72000 级，远好于 PSC=71、ARR=999 的 1000 级。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从定时器时钟到 PWM 波形，四个数字决定输出">
<text class="ts" x="380" y="24" text-anchor="middle">PWM 频率看 PSC 与 ARR，占空比看 CCR</text>
<rect class="b1" x="30" y="68" width="150" height="48" rx="9"/>
<rect class="b2" x="215" y="68" width="150" height="48" rx="9"/>
<rect class="b3" x="400" y="68" width="150" height="48" rx="9"/>
<rect class="b5" x="585" y="68" width="145" height="48" rx="9"/>
<line class="l" x1="180" y1="92" x2="215" y2="92" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="92" x2="400" y2="92" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="92" x2="585" y2="92" marker-end="url(#arr)"/>
<text class="ts" x="105" y="83" text-anchor="middle" dominant-baseline="middle">定时器时钟</text>
<text class="ts" x="105" y="102" text-anchor="middle" dominant-baseline="middle">72 MHz</text>
<text class="ts" x="290" y="83" text-anchor="middle" dominant-baseline="middle">预分频 PSC</text>
<text class="ts" x="290" y="102" text-anchor="middle" dominant-baseline="middle">计数时钟 1 MHz</text>
<text class="ts" x="475" y="83" text-anchor="middle" dominant-baseline="middle">ARR = 999</text>
<text class="ts" x="475" y="102" text-anchor="middle" dominant-baseline="middle">周期 1 kHz</text>
<text class="ts" x="657" y="83" text-anchor="middle" dominant-baseline="middle">CCR = 500</text>
<text class="ts" x="657" y="102" text-anchor="middle" dominant-baseline="middle">占空比 50%</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">APB 倍频 · PWM 模式极性 · 捕获溢出，是三个易错点</text>
</svg>
<figcaption>图 1：从定时器时钟到 PWM 波形，四个数字决定输出</figcaption>
</figure>

## 二、PWM 输出

```c
TIM_OC_InitTypeDef oc = {0};
oc.OCMode = TIM_OCMODE_PWM1;
oc.Pulse = 500;
oc.OCPolarity = TIM_OCPOLARITY_HIGH;
HAL_TIM_PWM_ConfigChannel(&htim, &oc, TIM_CHANNEL_1);
HAL_TIM_PWM_Start(&htim, TIM_CHANNEL_1);
```

舵机常用 50 Hz（20 ms 周期），脉宽 0.5～2.5 ms；直流电机常用几千 Hz。频率选错，舵机会抖、电机会有啸叫。

## 三、输入捕获测周期

输入捕获在边沿到来时把当前计数值锁存到 CCR。连续两次上升沿之差就是周期（注意计数器溢出时加一圈 ARR）。

应用：测转速（霍尔传感器）、测脉冲宽度（红外接收）、解码正交编码器。

> [!TIP] 用 DMA 搬捕获值
> 高频脉冲下中断可能来不及，用 DMA 把多次捕获值批量搬走更稳。

「溢出要加一圈」说起来容易，写起来最容易错。正确做法是**同时开更新中断**，用一个变量记溢出次数：

```c
volatile uint32_t ovf;            // 更新中断里 ovf++
uint32_t total = ovf * (ARR + 1) + cur_ccr;
uint32_t period = total - last_total;
```

关键是**读 CCR 和读溢出计数之间不能被打断**，否则可能凑出「旧的溢出数 + 新的 CCR」，算出来的周期会突然冒出一个离谱的值。现象很典型：测转速时偶尔跳一个几倍大的数。

量程也要先算一遍。定时器时钟 72 MHz、PSC=71 时计数时钟 1 MHz，16 位计数器一圈 65.5 ms：

```text
不处理溢出时最长只能测 65.5 ms  →  最低约 15 Hz
分辨率 1 µs，测 1 kHz（1000 µs）精度 0.1%，够用
测 100 kHz（10 µs）只有 10 个计数，精度 10%，太粗
```

所以**高频信号要减小 PSC 提高计数时钟，低频信号要处理溢出**，两头实在兼顾不了就换一个 32 位的定时器（TIM2 / TIM5）。

## 四、定时中断 vs 软件延时

| 方式 | 优点 | 缺点 |
| --- | --- | --- |
| `HAL_Delay` | 简单 | 阻塞，无法并行 |
| 定时器中断 | 时序精确、可与主循环并行 | 需要管理标志与优先级 |
| 定时器 + DMA | 适合周期波形与批量采样 | 配置复杂 |

多外设项目里应逐步从 `HAL_Delay` 迁到中断或状态机，见 [裸机架构与状态机](#/rtos/baremetal)。

## 例子：舵机 50 Hz 脉宽怎么算

舵机要求 20 ms 周期、0.5～2.5 ms 脉宽。定时器时钟 72 MHz：

```text
取 PSC = 72-1 → 计数时钟 1 MHz（1 μs 一次）
ARR = 20000-1 → 周期 20 ms（50 Hz）
0°   → CCR = 500  （0.5 ms）
90°  → CCR = 1500 （1.5 ms）
180° → CCR = 2500 （2.5 ms）
```

```c
__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, 1500);
```

若舵机抖动，先确认电源电流够不够，再量 PWM 频率是否为 50 Hz。

## 深化：PWM 模式极性会反相

- PWM1 与 PWM2 在计数前半段的有效电平相反，肉眼看到的是「控制反向」。
- 舵机对脉宽敏感而不是占空比百分比，频率必须接近 50 Hz。
- 输入捕获跨越 ARR 溢出时，周期计算要加上溢出次数。

> [!TIP] 先量波形再调参数
> 逻辑分析仪量频率和脉宽，比反复改 CCR 猜快得多。

## 进阶：编码器模式与定时器同步

高级定时器支持**正交编码器模式**：TI1/TI2 两路信号自动解码方向和计数，无需外部中断。配置要点：

- 两路都设为输入捕获，极性一致；
- 计数器按四倍频计数，分辨率提高 4 倍；
- 溢出时用溢出次数与当前计数值合成绝对位置。

多个定时器需要同步启动（如 PWM 互补输出与 ADC 触发）时，使用从模式：主定时器 TRGO 输出更新事件，从定时器以 ITRx 为时钟或触发源。这样相位关系由硬件保证，不受软件延迟影响。

## 常见坑

1. 算 PWM 频率时忽略 APB 倍频
2. 舵机用了 1 kHz 而不是 50 Hz
3. PWM 模式极性配反
4. 输入捕获没处理计数器溢出
5. 在中断里改 ARR 造成波形跳变

## 自测题

> [!QUESTION] 定时器时钟 72 MHz，PSC=71、ARR=999 时 PWM 频率是多少？
> 计数时钟 1 MHz，ARR+1=1000，频率 1 kHz；CCR=500 时占空比 50%。

> [!QUESTION] 为什么算出来频率差一倍？
> 可能忽略了 APB 预分频不为 1 时定时器时钟被倍频到 2 倍 APB 频率的规则。

> [!QUESTION] 舵机控制为什么常用 50 Hz？
> 舵机按 20 ms 周期内的脉宽（常见 0.5～2.5 ms）定位，频率偏离会导致抖动或无法到位。

> [!QUESTION] 输入捕获如何测周期？
> 记录连续同边沿的捕获值之差；若计数器在两次捕获间溢出，要加上溢出次数乘以 ARR。
