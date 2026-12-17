---
level: 基础
tags: [STM32, NVIC, 中断, 优先级, EXTI]
summary: NVIC 与外部中断：抢占优先级、响应优先级、中断向量与 EXTI 线映射，以及中断里为什么不能做长任务。
---

# NVIC 与外部中断

> [!ABSTRACT] 一句话版本
> - NVIC 管理所有中断的使能与优先级；优先级分组决定「能否嵌套」与「同时到来谁先响应」。
> - EXTI 把 GPIO 变化映射成中断事件；同一时刻多条 EXTI 线共享一个中断向量时要先判断来源。
> - 中断服务程序要短，复杂处理留给主循环或 RTOS 任务。

## 一、优先级分组

NVIC 把优先级寄存器拆成抢占优先级与响应优先级（子优先级）：

- **抢占优先级**不同：高优先级可以打断低优先级，形成嵌套；
- **抢占相同、响应不同**：同时挂起时高响应先执行，但不能互相打断；
- **完全相同**：按硬件中断号顺序响应。

分组位设置（`NVIC_PRIORITYGROUP_x`）决定两种优先级各占几位，整个工程应统一设置，不要中途改。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：外部中断从引脚到业务处理的完整路径">
<text class="ts" x="380" y="24" text-anchor="middle">中断负责“发生了什么”，主循环负责“怎么处理”</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="130" height="46" rx="9"/>
<rect class="b3" x="355" y="68" width="130" height="46" rx="9"/>
<rect class="b5" x="515" y="68" width="110" height="46" rx="9"/>
<rect class="b1" x="655" y="68" width="80" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="325" y1="91" x2="355" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="485" y1="91" x2="515" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="625" y1="91" x2="655" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">GPIO 变化</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">按键 / 传感器</text>
<text class="ts" x="260" y="82" text-anchor="middle" dominant-baseline="middle">EXTI</text>
<text class="ts" x="260" y="101" text-anchor="middle" dominant-baseline="middle">边沿检测</text>
<text class="ts" x="420" y="82" text-anchor="middle" dominant-baseline="middle">NVIC</text>
<text class="ts" x="420" y="101" text-anchor="middle" dominant-baseline="middle">优先级仲裁</text>
<text class="ts" x="570" y="82" text-anchor="middle" dominant-baseline="middle">ISR</text>
<text class="ts" x="570" y="101" text-anchor="middle" dominant-baseline="middle">短小精悍</text>
<text class="ts" x="695" y="82" text-anchor="middle" dominant-baseline="middle">主循环</text>
<text class="ts" x="695" y="101" text-anchor="middle" dominant-baseline="middle">处理业务</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">同号引脚共用 EXTI · 抢占优先级决定嵌套 · 标志必须清</text>
</svg>
<figcaption>图 1：外部中断从引脚到业务处理的完整路径</figcaption>
</figure>

## 二、外部中断的配置

外部中断链路是：GPIO 引脚 → SYSCFG 选择 EXTI 线 → EXTI 触发条件 → NVIC 使能。

```c
HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0);
HAL_NVIC_EnableIRQ(EXTI0_IRQn);
```

注意：**多个端口的同号引脚共用一条 EXTI 线**。PA0、PB0、PC0 只能有一个接到 EXTI0；配置时要通过 SYSCFG 选择。

## 三、中断服务程序怎么写

```c
void EXTI0_IRQHandler(void) {
    HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0);  // 清标志并回调
}

void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin) {
    if (GPIO_Pin == GPIO_PIN_0) event_flag = 1;
}
```

回调里只置标志，不处理业务逻辑。共享标志加 `volatile`，多字节数据要在关中断或临界区里访问。

## 四、常见异常

| 现象 | 原因 |
| --- | --- |
| 中断进不去 | NVIC 没使能、EXTI 线映射错、触发条件不匹配 |
| 反复进入中断 | 标志没清、按键抖动、电平一直有效 |
| 高优先级没打断 | 抢占优先级设置相同 |
| 随机复位 | 栈溢出、中断里调用不可重入函数 |

<figure class="fig">
<svg viewBox="0 0 760 280" class="dg" role="img" aria-label="图 2：抢占优先级能打断，子优先级只决定排队顺序">
<text class="th" x="380" y="30" text-anchor="middle">抢占优先级能打断，子优先级只管排队</text>
<text class="ts" x="40" y="86" dominant-baseline="middle">抢占不同</text>
<rect class="bg" x="140" y="70" width="120" height="32" rx="7"/>
<text class="ts" x="200" y="86" text-anchor="middle" dominant-baseline="middle">主循环</text>
<rect class="b1" x="260" y="70" width="100" height="32" rx="7"/>
<text class="ts" x="310" y="86" text-anchor="middle" dominant-baseline="middle">A 执行</text>
<rect class="b4" x="360" y="70" width="120" height="32" rx="7"/>
<text class="ts" x="420" y="86" text-anchor="middle" dominant-baseline="middle">B 抢占</text>
<rect class="b1" x="480" y="70" width="100" height="32" rx="7"/>
<text class="ts" x="530" y="86" text-anchor="middle" dominant-baseline="middle">A 继续</text>
<rect class="bg" x="580" y="70" width="120" height="32" rx="7"/>
<text class="ts" x="640" y="86" text-anchor="middle" dominant-baseline="middle">主循环</text>
<line class="ld" x1="360" y1="56" x2="360" y2="110"/>
<text class="ta" x="360" y="48" text-anchor="middle">B 到达，立刻打断</text>
<text class="ts" x="40" y="176" dominant-baseline="middle">抢占相同</text>
<rect class="bg" x="140" y="160" width="120" height="32" rx="7"/>
<text class="ts" x="200" y="176" text-anchor="middle" dominant-baseline="middle">主循环</text>
<rect class="b1" x="260" y="160" width="160" height="32" rx="7"/>
<text class="ts" x="340" y="176" text-anchor="middle" dominant-baseline="middle">A 执行完</text>
<rect class="b2" x="420" y="160" width="160" height="32" rx="7"/>
<text class="ts" x="500" y="176" text-anchor="middle" dominant-baseline="middle">B 再执行</text>
<rect class="bg" x="580" y="160" width="120" height="32" rx="7"/>
<text class="ts" x="640" y="176" text-anchor="middle" dominant-baseline="middle">主循环</text>
<line class="ld" x1="330" y1="146" x2="330" y2="200"/>
<text class="ta" x="330" y="138" text-anchor="middle">B 到达，但要等</text>
<rect class="bg" x="40" y="214" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="232" text-anchor="middle" dominant-baseline="middle">抢占优先级决定「能不能打断」，子优先级只决定「同时挂起时谁先跑」</text>
<text class="ts" x="380" y="250" text-anchor="middle" dominant-baseline="middle">分组决定这两个字段各占几位，整个工程必须统一，中途改组等于把优先级全打乱</text>
</svg>
<figcaption>图 2：同样是「B 的优先级高」，两种配置下行为完全不同——区别只在抢占位</figcaption>
</figure>

上面表格里「高优先级没打断」这一条，根源就在这张图：**只有抢占优先级不同才能打断**。两个中断抢占优先级相同、只是子优先级不同时，先来的那个会一直执行到结束，后来的只能排队——哪怕它子优先级更高。

子优先级只在一种场合起作用：**两个中断同时挂起**，这时比子优先级决定谁先跑。它永远不会造成抢占。

> [!WARNING] 分组必须全工程统一
> `HAL_NVIC_SetPriorityGrouping()` 决定 4 个优先级位里有几位算抢占、几位算子优先级。> 如果某个库在初始化时又调了一次、改成了别的分组，之前配好的所有优先级含义都会变——> 现象是「明明设了高优先级却不抢占」，而代码看起来一点问题都没有。> 在 `main()` 里设一次，之后任何地方都不要再碰。

## 例子：两个中断的优先级怎么排

假设按键 EXT0 与定时器 TIM2 都使用中断：

```c
HAL_NVIC_SetPriority(EXTI0_IRQn, 1, 0);  // 抢占 1
HAL_NVIC_SetPriority(TIM2_IRQn,   3, 0);  // 抢占 3
```

抢占数值越小优先级越高，所以按键可以打断定时器中断。反过来则不行。

如果希望两个中断同时挂起时按键先执行但不允许嵌套，就把两者抢占优先级设为相同、响应优先级设为不同。

## 深化：优先级分组要全局一致

- 工程中不同模块各自调用分组设置，最后生效的是最后一次调用，行为难以预测。
- 按键消抖与显示扫描都靠定时中断时，要给它们不同的抢占优先级。
- 高优先级中断里调用 `printf` 极易造成阻塞与重入问题。

> [!TIP] 中断里只置标志
> 中断越短，最坏响应时间越容易估算。

## 进阶：尾链与晚到中断

Cortex-M 的 NVIC 支持**尾链（tail-chaining）**：连续两个中断之间不必完整出栈/入栈，可节省十几个时钟周期。这解释了为什么“两个中断接连到来”比想象中快。

**晚到中断（late arriving）**：高优先级中断在低优先级中断的入栈阶段到来时，CPU 会直接转去服务高优先级，避免重复保存现场。

这两个机制说明：中断优先级设置 不只是“谁先执行”，还影响栈使用与最坏延迟。真正需要精确控制时，用 DWT 周期计数器测量 ISR 执行时间，而不是靠估算。

## 延伸阅读

- [Cortex-M 内核：寄存器、特权级与异常入栈](#/stm32/cortex-m)：异常入栈的 8 个字、EXC_RETURN 与 PendSV
- [中断服务程序设计：共享数据、临界区与竞态](#/rtos/isr-design)：volatile 不够用的原因、临界区与无锁方案

## 常见坑

1. NVIC 忘了使能
2. 多个同号引脚都配置成 EXTI0
3. 中断标志没清导致反复进入
4. 抢占优先级相同却期望嵌套
5. 在中断里做长延时或打印日志

## 自测题

> [!QUESTION] 抢占优先级与响应优先级的区别是什么？
> 抢占优先级不同才能形成中断嵌套；响应优先级只在同时挂起时决定先后顺序，不能互相打断。

> [!QUESTION] PA0 和 PB0 能同时接到 EXTI0 吗？
> 不能。同号引脚共享一条 EXTI 线，需要通过 SYSCFG 选择其中一个端口。

> [!QUESTION] 为什么中断服务程序要短？
> 中断越长，系统最坏响应时间越难估计，还容易引发重入、栈溢出与优先级反转问题。

> [!QUESTION] 中断反复进入最常见的原因是什么？
> 中断标志没有清除，或按键抖动、电平一直有效导致边沿重复触发。
