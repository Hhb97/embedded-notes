---
level: 进阶
tags: [STM32, ADC, DMA, 采样, 参考电压]
summary: ADC 与 DMA 采样：分辨率、参考电压、采样时间与转换时间的关系，以及多通道循环采样的正确配置。
---

# ADC 与 DMA 采样

> [!ABSTRACT] 一句话版本
> - ADC 输出码值 = 输入电压 / 参考电压 × (2^位数 - 1)；参考电压不准，读数一定不准。
> - 采样时间太短会导致电容未充满，读数偏低；信号源阻抗越大，需要的采样时间越长。
> - 多通道连续采样交给 DMA，CPU 只处理一批完成后的数据。

## 一、先把参考电压搞清楚

12 位 ADC、3.3 V 参考电压时，1 LSB ≈ 3.3 / 4095 ≈ 0.806 mV。若实际 VREF 是 3.2 V 而代码按 3.3 V 算，读数会整体偏差约 3%。

精度要求高时：

- 用外部基准源接到 VREF+；
- 或测量内部参考电压反推 actual VDDA；
- 在软件里做校准，而不是只调比例系数。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从模拟量到可用数据，每一步都会引入误差">
<text class="ts" x="380" y="24" text-anchor="middle">ADC 的精度由参考电压、采样时间和信号源共同决定</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="105" height="46" rx="9"/>
<rect class="b1" x="665" y="68" width="70" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="640" y1="91" x2="665" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">传感器</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">模拟电压</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">采样电容</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">需要充电时间</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">ADC 转换</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">分辨率 / VREF</text>
<text class="ts" x="587" y="82" text-anchor="middle" dominant-baseline="middle">DMA</text>
<text class="ts" x="587" y="101" text-anchor="middle" dominant-baseline="middle">搬运结果</text>
<text class="ts" x="700" y="82" text-anchor="middle" dominant-baseline="middle">滤波</text>
<text class="ts" x="700" y="101" text-anchor="middle" dominant-baseline="middle">软件处理</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">12 位 / 3.3V ≈ 0.806 mV 每 LSB · 采样不足会读数偏低</text>
</svg>
<figcaption>图 1：从模拟量到可用数据，每一步都会引入误差</figcaption>
</figure>

## 二、采样时间不是越快越好

ADC 内部有采样电容，需要时间通过信号源阻抗充电。源阻抗 10 kΩ 与 1 kΩ 所需采样时间完全不同。

```c
hadc.Init.SamplingTime = ADC_SAMPLETIME_71CYCLES_5;
```

读数跳动大、随通道变化偏移时，先增大采样时间，再考虑加跟随器。

## 三、多通道 DMA 循环采样

配置要点：

- 扫描模式开启，按 Rank 顺序排列通道；
- DMA 设为循环模式，长度 = 通道数 × 每通道采样点数；
- 用半传输/传输完成回调取数，不要在中断里做复杂运算。

数据缓冲区要按「通道优先」还是「时间优先」排列，取决于 DMA 搬运顺序；取数前先确认。

## 四、软件滤波怎么选

| 方法 | 适合 | 代价 |
| --- | --- | --- |
| 滑动平均 | 白噪声、慢变化信号 | 有延迟，窗越大越明显 |
| 中值滤波 | 偶发尖峰 | 排序开销 |
| 一阶低通 | 连续量控制 | 参数需按采样率调 |

> [!TIP] 先画波形再谈滤波
> 用 DMA 采一批数据打到 PC 上看波形，比盲调滤波参数有效得多。

## 例子：把 ADC 码值换成电压

12 位 ADC、VREF=3.300 V，读到的码值为 2048：

```text
Vin = 2048 / 4095 × 3.300 ≈ 1.650 V
```

若 VREF 实际只有 3.200 V 而代码按 3.300 V 算，结果变成 1.650 V，真值其实是 `2048/4095×3.200 ≈ 1.600 V`，误差约 3%。

验证方法：输入一个已知的精密电压（如 1.000 V），比较 ADC 换算值与万用表读数；差值稳定说明是参考电压问题，抖动说明是采样时间或噪声问题。

## 深化：VREF 与 VDDA 不一定相同

- 很多小封装 MCU 的 VREF+ 与 VDDA 内部相连，电源纹波会直接变成 ADC 噪声。
- 电池供电时 VDDA 随电量下降，按固定 3.3 V 换算会得到错误读数。
- INTERNALREF 通道可用于反推实际参考电压，但要在芯片校准值有效时使用。

> [!TIP] 先稳参考再谈位数
> 16 位 ADC 配上 5% 的电源误差，实际精度可能还不如 10 位。

## 进阶：过采样与注入通道

提高 ADC 有效位数（ENOB）的廉价办法是**过采样**：以 4^N 倍速率采样后求平均，理论上可多获得 N 位分辨率。代价是采样时间变长，且要求噪声足够（抖动反而有利）。

注入通道用于突发事件（如过流保护）：它会打断规则通道序列，转换完成后自动回到原序列。配置时要给注入通道单独设触发源与数据寄存器，否则读到的是规则通道结果。

ADC 的时钟不能超过手册上限；分频过大虽安全，但会降低采样率并影响高速信号。

## 常见坑

1. 采样时间设得过短
2. 参考电压与代码假设不一致
3. DMA 缓冲区排列顺序理解错
4. 在中断里做浮点滤波
5. 信号源阻抗过高且没有跟随器

## 自测题

> [!QUESTION] 12 位 ADC、3.3 V 参考时 1 LSB 约多少？
> 约 0.806 mV（3.3/4095）；参考电压偏差会直接变成比例误差。

> [!QUESTION] 采样时间太短会怎样？
> 采样电容未充满，读数偏低且随源阻抗变化；高阻抗信号源需要更长采样时间或跟随器。

> [!QUESTION] 多通道 ADC 为什么要配 DMA？
> 避免 CPU 逐次读取与搬运，DMA 可按扫描顺序把结果批量写入缓冲区，CPU 只处理成批数据。

> [!QUESTION] 电池供电时 ADC 换算为什么要小心？
> VDDA 随电量下降，若仍按固定 3.3 V 换算会产生系统偏差；应测量内部参考反推实际电压。
