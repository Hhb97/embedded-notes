---
level: 基础
tags: [STM32, 时钟树, PLL, HSI, HSE, 系统时钟]
summary: STM32 时钟树入门：HSI/HSE/PLL 与 AHB、APB 分频的关系，为什么外设「没反应」常常是时钟没开。
---

# STM32 选型与时钟树

> [!ABSTRACT] 一句话版本
> - STM32 上电默认用内部 HSI（常见 8 MHz）；要跑到最高主频需切到外部晶振并经 PLL 倍频。
> - 总线时钟分域：AHB 给核心与 DMA，APB1/APB2 给外设；不同系列上限不同，必须查手册。
> - 外设使用前要使能对应总线时钟，这是 HAL 项目里最常见的「代码没错但没反应」。

## 一、选型先看四件事

| 维度 | 要看什么 | 常见选择 |
| --- | --- | --- |
| 内核与主频 | M0/M3/M4/M7，72/168/480 MHz | 学习用 F103/F401 足够 |
| Flash / RAM | 决定能否跑 RTOS 与协议栈 | 至少 64 KB Flash、20 KB RAM 更从容 |
| 外设数量 | ADC、定时器、串口、DMA 通道 | 按项目需求留 30% 余量 |
| 封装与引脚 | 引脚数决定能接多少外设 | LQFP48 适合学习，LQFP100 适合项目 |

> [!NOTE] 别只看主频
> 主频高不等于项目做得快。DMA、中断优先级和外设能力往往更影响系统表现。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从时钟源到外设的路径，任何一级没打开，外设都“没反应”">
<text class="ts" x="380" y="24" text-anchor="middle">时钟是 STM32 的第一张地图</text>
<rect class="b1" x="25" y="62" width="130" height="46" rx="9"/>
<rect class="b2" x="185" y="62" width="120" height="46" rx="9"/>
<rect class="b3" x="335" y="62" width="120" height="46" rx="9"/>
<rect class="b5" x="490" y="36" width="120" height="40" rx="9"/>
<rect class="b5" x="490" y="92" width="120" height="40" rx="9"/>
<rect class="b1" x="640" y="62" width="100" height="46" rx="9"/>
<line class="l" x1="155" y1="85" x2="185" y2="85" marker-end="url(#arr)"/>
<line class="l" x1="305" y1="85" x2="335" y2="85" marker-end="url(#arr)"/>
<line class="l" x1="455" y1="76" x2="490" y2="56" marker-end="url(#arr)"/>
<line class="l" x1="455" y1="94" x2="490" y2="112" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="112" x2="640" y2="85" marker-end="url(#arr)"/>
<text class="ts" x="90" y="76" text-anchor="middle" dominant-baseline="middle">HSI / HSE</text>
<text class="ts" x="90" y="95" text-anchor="middle" dominant-baseline="middle">8 MHz 时钟源</text>
<text class="ts" x="245" y="76" text-anchor="middle" dominant-baseline="middle">PLL</text>
<text class="ts" x="245" y="95" text-anchor="middle" dominant-baseline="middle">倍频到 72 MHz</text>
<text class="ts" x="395" y="76" text-anchor="middle" dominant-baseline="middle">SYSCLK</text>
<text class="ts" x="395" y="95" text-anchor="middle" dominant-baseline="middle">系统时钟</text>
<text class="ts" x="550" y="47" text-anchor="middle" dominant-baseline="middle">AHB → HCLK</text>
<text class="ts" x="550" y="66" text-anchor="middle" dominant-baseline="middle">内核 / DMA</text>
<text class="ts" x="550" y="103" text-anchor="middle" dominant-baseline="middle">APB1 / APB2</text>
<text class="ts" x="550" y="122" text-anchor="middle" dominant-baseline="middle">外设时钟</text>
<text class="ts" x="690" y="76" text-anchor="middle" dominant-baseline="middle">外设</text>
<text class="ts" x="690" y="95" text-anchor="middle" dominant-baseline="middle">需单独使能</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">HSE 精度高 · PLL 提主频 · APB 分频决定外设上限</text>
</svg>
<figcaption>图 1：从时钟源到外设的路径，任何一级没打开，外设都“没反应”</figcaption>
</figure>

## 二、时钟从哪来

- **HSI**：内部 RC 振荡器，启动快、精度一般，常用于默认时钟。
- **HSE**：外部晶振或时钟源，精度高，是 USB、串口等时序敏感外设的首选。
- **PLL**：把输入时钟倍频到系统时钟。F1 系列常见配置是 HSE 8 MHz → PLL ×9 → 72 MHz。
- **LSI / LSE**：低速时钟，给看门狗与 RTC 用，见 [RTC、看门狗与低功耗](#/periph/rtc-lp)。

## 三、总线分频要一起看

系统时钟 SYSCLK 经 AHB 分频给 HCLK，再经 APB1/APB2 分频给外设。F1 系列常见上限：APB1 36 MHz、APB2 72 MHz。

定时器时钟还有一个细节：当对应 APB 预分频不为 1 时，定时器时钟会被倍频到 2 倍 APB 频率。计算 PWM 频率时要把这一点算进去，见 [定时器：PWM 与输入捕获](#/stm32/timer)。

<figure class="fig">
<svg viewBox="0 0 760 340" class="dg" role="img" aria-label="图 2：F1 系列从 HSE 到各总线与定时器的时钟树">
<text class="th" x="380" y="30" text-anchor="middle">时钟树：8 MHz 进来，72 MHz 出去</text>
<rect class="b1" x="30" y="60" width="120" height="44" rx="9"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">HSE 8 MHz</text>
<line class="la" x1="150" y1="82" x2="172" y2="82" marker-end="url(#arr-a)"/>
<rect class="b2" x="176" y="60" width="106" height="44" rx="9"/>
<text class="ts" x="229" y="82" text-anchor="middle" dominant-baseline="middle">PLL ×9</text>
<line class="la" x1="282" y1="82" x2="304" y2="82" marker-end="url(#arr-a)"/>
<rect class="b3" x="308" y="60" width="146" height="44" rx="9"/>
<text class="ts" x="381" y="82" text-anchor="middle" dominant-baseline="middle">SYSCLK 72 MHz</text>
<line class="la" x1="454" y1="82" x2="476" y2="82" marker-end="url(#arr-a)"/>
<rect class="b1" x="480" y="60" width="110" height="44" rx="9"/>
<text class="ts" x="535" y="82" text-anchor="middle" dominant-baseline="middle">AHB /1</text>
<line class="la" x1="590" y1="82" x2="612" y2="82" marker-end="url(#arr-a)"/>
<rect class="b2" x="616" y="60" width="120" height="44" rx="9"/>
<text class="ts" x="676" y="82" text-anchor="middle" dominant-baseline="middle">HCLK 72 MHz</text>
<line class="l" x1="676" y1="104" x2="676" y2="130"/>
<line class="l" x1="250" y1="130" x2="676" y2="130"/>
<line class="la" x1="250" y1="130" x2="250" y2="154" marker-end="url(#arr-a)"/>
<line class="la" x1="560" y1="130" x2="560" y2="154" marker-end="url(#arr-a)"/>
<rect class="b4" x="170" y="156" width="160" height="44" rx="9"/>
<text class="ts" x="250" y="178" text-anchor="middle" dominant-baseline="middle">APB1 /2 → 36 MHz</text>
<rect class="b2" x="480" y="156" width="160" height="44" rx="9"/>
<text class="ts" x="560" y="178" text-anchor="middle" dominant-baseline="middle">APB2 /1 → 72 MHz</text>
<line class="la" x1="250" y1="200" x2="250" y2="224" marker-end="url(#arr-a)"/>
<line class="la" x1="560" y1="200" x2="560" y2="224" marker-end="url(#arr-a)"/>
<rect class="b3" x="160" y="226" width="180" height="46" rx="9"/>
<text class="ts" x="250" y="241" text-anchor="middle" dominant-baseline="middle">TIM2~7 时钟 ×2</text>
<text class="ta" x="250" y="259" text-anchor="middle" dominant-baseline="middle">= 72 MHz</text>
<rect class="b2" x="470" y="226" width="180" height="46" rx="9"/>
<text class="ts" x="560" y="241" text-anchor="middle" dominant-baseline="middle">TIM1/8 时钟 ×1</text>
<text class="ta" x="560" y="259" text-anchor="middle" dominant-baseline="middle">= 72 MHz</text>
<rect class="bg" x="40" y="286" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="304" text-anchor="middle" dominant-baseline="middle">APB 预分频不为 1 时，挂在它下面的定时器时钟会被自动倍频到 2 倍</text>
<text class="ts" x="380" y="322" text-anchor="middle" dominant-baseline="middle">所以 APB1 只有 36 MHz，TIM2~7 却是 72 MHz——PWM 频率算差一倍多半漏了这条</text>
</svg>
<figcaption>图 2：F1 的典型时钟树。注意最下面那层的 ×2，它是 PWM 频率算错的头号原因</figcaption>
</figure>

这条倍频规则不是为了为难人，而是为了**让所有定时器都能跑满 72 MHz**。APB1 被限制在 36 MHz（总线上挂的外设扛不住更高），但挂在它上面的 TIM2~7 如果也只有 36 MHz，PWM 分辨率就白白少一半。于是硬件在定时器那一路单独加了个 ×2。

记住一句话就够：**APB 分频系数只要不是 1，定时器时钟就是 APB 的两倍。**分频是 1 时则不倍频（APB2 正是这种情况，所以 TIM1 也是 72 MHz，和 TIM2~7 一样）。

实际踩坑的样子是这样的：按 36 MHz 算出 PSC，烧进去发现 PWM 频率正好是期望值的两倍，或者串口波特率差一倍。**凡是「差整整一倍」，先查这里，不要怀疑计算公式。**

> [!TIP] 不确定就让芯片自己告诉你
> 调用 `HAL_RCC_GetPCLK1Freq()` 和 `HAL_RCC_GetSysClockFreq()` 打印出来，> 比翻手册快，也比凭记忆可靠。定时器那一路可以直接用 `HAL_RCC_GetPCLK1Freq() * 2` 验证。

## 四、用 HAL 配置时钟

CubeMX 生成的 `SystemClock_Config()` 做了四件事：使能 HSE、配置 PLL、切换 SYSCLK、设置各总线分频。

```c
RCC_OscInitTypeDef osc = {0};
osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
osc.HSE = RCC_HSE_ON;
osc.PLL.PLLState = RCC_PLL_ON;
osc.PLL.PLLSource = RCC_PLLSOURCE_HSE;
osc.PLL.PLLMUL = RCC_PLL_MUL9;   // 8 MHz × 9 = 72 MHz
HAL_RCC_OscConfig(&osc);
```

如果外部晶振没焊或参数不对，程序可能停在时钟切换处。调试时先确认 HSE 是否就绪，再怀疑业务逻辑。

## 例子：验证 PLL 是否真的跑在 72 MHz

CubeMX 配置 HSE=8 MHz、PLL×9 后，把 MCO 引脚输出系统时钟：

```c
HAL_RCC_MCOConfig(RCC_MCO, RCC_MCO1SOURCE_SYSCLK, RCC_MCODIV_1);
```

用示波器或频率计测 PA8，应看到约 72 MHz。若只有 8 MHz，说明仍在使用 HSE 或 HSI，PLL 切换失败。

再测一次 APB1 定时器时钟：PWM 频率算出来总是差一倍时，多半是没算 APB 倍频规则。

## 深化：定时器时钟有隐藏的倍频

- 当 APB 预分频大于 1 时，定时器时钟通常是 APB 时钟的 2 倍。
- 算 PWM 频率前先确认定时器实际时钟源，不要直接用 APB 数值。
- USB 对时钟精度要求高，通常必须用 HSE 而非 HSI。

> [!TIP] PWM 频率算不对先查时钟
> 同样的预分频和自动重装载值，定时器时钟不同，输出频率会差一倍。

## 进阶：时钟精度与 USB/串口误差

HSI 典型精度约 ±1%，USB 全速要求更严，因此 USB 必须用 HSE。串口波特率误差也要算：

```text
总误差 ≈ 晶振误差 + 分频取整误差
异步串口容忍约 ±2%～3%，超过就出现误码
```

动态调频（降频省电）时要重新计算依赖时钟的外设：UART 波特率、定时器 PWM、SPI 速率都会跟着变。稳妥做法是切换前先关闭相关外设，切换后重新初始化。

另外注意 PLL 锁定时间：从 HSE 切到 PLL 后要等待 `PLLRDY`，否则第一条指令可能在时钟未稳时执行。

## 常见坑

1. 外设没用却忘了使能时钟
2. HSE 没起振就切换到 PLL
3. APB 分频超过手册上限
4. 用 HSI 做 USB 时钟
5. 算定时器频率时忽略倍频规则

## 自测题

> [!QUESTION] STM32 上电默认用什么时钟？
> 通常使用内部 HSI（常见 8 MHz）；要跑更高主频需使能 HSE 并配置 PLL。

> [!QUESTION] 为什么外设初始化后仍没反应？
> 最常见原因是没有使能该外设所在的总线时钟；HAL 中对应 `__HAL_RCC_xxx_CLK_ENABLE()`。

> [!QUESTION] F1 系列常见的 HSE 8 MHz 经 PLL 到 72 MHz 怎么算？
> PLL 倍频系数设为 9，8 MHz × 9 = 72 MHz。

> [!QUESTION] USB 为什么通常必须用 HSE？
> USB 对时钟精度要求严格，内部 RC 振荡器精度不足，容易导致枚举失败或通信错误。
