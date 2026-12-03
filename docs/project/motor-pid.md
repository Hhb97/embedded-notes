---
level: 进阶
tags: [项目, 电机, PID, PWM, 编码器]
summary: 电机闭环控制：PWM 驱动、编码器测速、PID 参数整定，以及采样周期与限幅这些决定实际效果的关键细节。
---

# 电机控制与 PID 小车

> [!ABSTRACT] 一句话版本
> - 闭环 = 给定值 - 测量值 → PID → PWM 输出；方向、限幅与积分饱和都要显式处理。
> - PID 的采样周期必须固定，不然微分项会被噪声和抖动放大。
> - 先做开环 PWM 确认硬件，再加测速，最后才上闭环。

## 一、先验证硬件

单独给 PWM 看电机是否转、转速是否与占空比大致成正比；确认 H 桥方向引脚逻辑；量电流确认驱动能力。

> [!CAUTION] 先限流再调速度
> 电机堵转电流远大于运行电流。调试时电源设限流，避免烧驱动。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：闭环控制的信号流，反馈通道决定上限">
<text class="ts" x="380" y="24" text-anchor="middle">先开环验证硬件，再闭环调参数</text>
<rect class="b1" x="25" y="68" width="130" height="46" rx="9"/>
<rect class="b2" x="185" y="68" width="130" height="46" rx="9"/>
<rect class="b3" x="345" y="68" width="130" height="46" rx="9"/>
<rect class="b5" x="505" y="68" width="120" height="46" rx="9"/>
<rect class="b1" x="655" y="68" width="80" height="46" rx="9"/>
<line class="l" x1="155" y1="91" x2="185" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="315" y1="91" x2="345" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="475" y1="91" x2="505" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="625" y1="91" x2="655" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="90" y="82" text-anchor="middle" dominant-baseline="middle">目标速度</text>
<text class="ts" x="90" y="101" text-anchor="middle" dominant-baseline="middle">给定值</text>
<text class="ts" x="250" y="82" text-anchor="middle" dominant-baseline="middle">PID 计算</text>
<text class="ts" x="250" y="101" text-anchor="middle" dominant-baseline="middle">P + I + D</text>
<text class="ts" x="410" y="82" text-anchor="middle" dominant-baseline="middle">PWM 输出</text>
<text class="ts" x="410" y="101" text-anchor="middle" dominant-baseline="middle">限幅后驱动</text>
<text class="ts" x="565" y="82" text-anchor="middle" dominant-baseline="middle">电机 + 编码器</text>
<text class="ts" x="565" y="101" text-anchor="middle" dominant-baseline="middle">产生脉冲</text>
<text class="ts" x="695" y="82" text-anchor="middle" dominant-baseline="middle">测速反馈</text>
<text class="ts" x="695" y="101" text-anchor="middle" dominant-baseline="middle">回到误差</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">固定 DT · 积分限幅 · 输出限幅，是 PID 三大工程细节</text>
</svg>
<figcaption>图 1：闭环控制的信号流，反馈通道决定上限</figcaption>
</figure>

## 二、测速与滤波

编码器或霍尔传感器输出脉冲，用输入捕获或外部中断计数。单位时间脉冲数换算成转速。

低速时抖动明显，可用中值滤波；高速时计数溢出要及时清零。测速周期与 PID 周期保持一致。

## 三、PID 实现要点

```c
err = target - measured;
integral += err;
if (integral > I_MAX) integral = I_MAX;   // 抗积分饱和
deriv = (err - last_err) / DT;
out = KP*err + KI*integral + KD*deriv;
if (out > OUT_MAX) out = OUT_MAX;
if (out < -OUT_MAX) out = -OUT_MAX;
```

三个细节：积分限幅、输出限幅、固定采样周期。缺任何一个，实车上都会表现为抖动或超调。

## 四、整定顺序

1. 只用 P：从小往大调，直到有轻微振荡；
2. 加 I：消除稳态误差，注意积分饱和；
3. 加 D：抑制超调，噪声大时先滤波；
4. 用阶跃响应验证：超调、调节时间、稳态误差。

> [!TIP] 记录数据再调参
> 把目标与实际转速通过串口发到 PC 画图，比凭肉眼“看车走直不直”高效得多。

## 例子：一次 PID 计算

目标 1000 脉冲/秒，实测 940，采样周期 10 ms：

```text
err  = 60
P    = 0.8 × 60 = 48
积分 = 上次 200 + 60 = 260（上限 500）
I    = 0.02 × 260 = 5.2
微分 = (60 - 55) / 0.01 = 500 → D = 0.001 × 500 = 0.5
out  = 48 + 5.2 + 0.5 = 53.7
```

PWM 占空比在原基础上加 53.7（限幅到 ±100）。连续几次后若误差仍为正，积分项继续累积，直到稳态误差消失。

## 深化：PID 不是万能的

- 机械摩擦与死区会造成低速爬不动，需要死区补偿。
- 采样周期不稳定时，微分项会把抖动放大成尖峰。
- 差速小车的两个轮子要分别闭环，再在上层做航向控制。

> [!TIP] 先画阶跃响应
> 超调量与调节时间是判断参数好坏的客观依据。

## 进阶：前馈与扰动观测

单纯反馈 PID 对快速变化的负载响应慢。进阶做法是加入前馈：

```text
out = PID(err) + Kff × target_dot
```

目标速度变化时先给一个预估输出，反馈项只修正剩余误差，跟踪性能明显提高。

摩擦与死区可用死区补偿：输出绝对值小于 `deadzone` 时直接设为最小有效值并带符号。对周期性负载扰动，可加入重复控制或扰动观测器，但调参复杂度显著上升，建议先把基础 PID 做扎实。

## 常见坑

1. 不限制电流直接调电机
2. 积分无限累积导致饱和
3. 采样周期随主循环波动
4. 编码器计数在中断里做复杂滤波
5. 只凭肉眼调 PID 参数

## 自测题

> [!QUESTION] 电机闭环控制的信号流是什么？
> 目标速度与实际测速求误差，经 PID 计算后输出限幅 PWM，驱动电机并由编码器反馈测速。

> [!QUESTION] PID 实现中必须处理的三个工程细节是什么？
> 固定采样周期 DT、积分限幅（抗饱和）、输出限幅；否则容易抖动或超调。

> [!QUESTION] 为什么调试电源要设限流？
> 电机堵转电流远大于正常运行电流，限流能避免调试过程中烧毁驱动器。

> [!QUESTION] PID 整定的推荐顺序是什么？
> 先调 P 到轻微振荡，再加 I 消除稳态误差并防饱和，最后加 D 抑制超调，并用阶跃响应验证。
