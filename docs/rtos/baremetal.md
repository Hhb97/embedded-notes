---
level: 基础
tags: [裸机, 状态机, 超级循环, 定时调度, 非阻塞]
summary: 裸机系统怎么写出可维护的结构：超级循环、事件标志与时间片调度，以及什么时候才该上 RTOS。
---

# 裸机架构与状态机

> [!ABSTRACT] 一句话版本
> - 裸机不等于混乱：用事件标志 + 状态机 + 定时调度，也能写出清晰的非阻塞程序。
> - 任何超过几毫秒的阻塞延时都会拖慢整个系统，按键扫描和显示刷新都不能等。
> - 当你需要抢占、任务隔离或复杂同步时，才考虑 FreeRTOS。

## 一、超级循环的问题

最基础的 `while(1) { task1(); task2(); }` 能跑，但一旦某个任务里有 `delay_ms(100)`，其他任务就被迫等 100 ms。

改进思路：把「等待」改成「记录时间戳」：

```c
if (tick_ms - last_key_tick >= 10) {
    last_key_tick = tick_ms;
    key_scan();
}
```

 tick 由定时器中断提供，主循环只判断时间是否到。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：裸机的推荐结构——中断只置标志，主循环用状态机消费事件">
<text class="ts" x="380" y="24" text-anchor="middle">裸机也可以很优雅</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="660" y="68" width="75" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="635" y1="91" x2="660" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">定时器 tick</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">1 ms 基准</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">中断置标志</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">不处理业务</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">主循环</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">按状态机处理</text>
<text class="ts" x="585" y="82" text-anchor="middle" dominant-baseline="middle">外设</text>
<text class="ts" x="585" y="101" text-anchor="middle" dominant-baseline="middle">显示 / 通信</text>
<text class="ts" x="697" y="82" text-anchor="middle" dominant-baseline="middle">完成</text>
<text class="ts" x="697" y="101" text-anchor="middle" dominant-baseline="middle">回到 IDLE</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">统一 tick · 非阻塞任务 · 显式状态，是三个支柱</text>
</svg>
<figcaption>图 1：裸机的推荐结构——中断只置标志，主循环用状态机消费事件</figcaption>
</figure>

## 二、事件标志与状态机

中断只置事件位，主循环按状态机处理：

- `EV_KEY_DOWN`：按键事件；
- `EV_UART_FRAME`：收到一帧；
- `EV_SENSOR_READY`：采样完成。

状态机用显式状态（IDLE / WAITING / DONE）表达流程，比多个全局 flag 互相组合更容易推理。

## 三、什么时候上 RTOS

| 场景 | 裸机够不够 |
| --- | --- |
| 一两个外设、流程固定 | 够 |
| 多个独立周期任务 | 勉强，需小心时间片 |
| 需要抢占、任务隔离、队列与互斥 | 上 RTOS |
| 涉及网络协议栈与文件系统 | 基本必须上 RTOS |

见 [FreeRTOS：任务、同步与优先级反转](#/rtos/freertos)。

## 四、时间基准要统一

系统中应只有一个毫秒 tick 来源。多个模块各用自己的延时循环，时间关系就无法推理。

> [!TIP] 用 tick 差而不是相等判断
> `if (tick - last >= period)` 能容忍偶尔漏拍；`if (tick == last + period)` 在中断延迟后会直接错过。

## 例子：把 delay 改成非阻塞

阻塞版：

```c
while (1) { key_scan(); delay_ms(20); display_refresh(); }
```

改成非阻塞版：

```c
if (tick_ms - last_key >= 20) {
    last_key = tick_ms;
    key_scan();
}
if (tick_ms - last_disp >= 30) {
    last_disp = tick_ms;
    display_refresh();
}
```

用逻辑分析仪量两个任务的周期，应该分别稳定在 20 ms 和 30 ms 附近，而不是互相累加。

## 深化：状态机比标志位组合好读

- 多个 flag 的组合会产生大量隐含状态，例如“按下了但还没松开又超时”。
- 状态机把合法转移显式写出来，非法转移可以直接忽略或报错。
- 每个状态都要有超时出口，否则系统可能永远停在中间状态。

> [!TIP] 阻塞是裸机的隐形税
> 一个 delay_ms(100) 会让所有其他任务的最坏响应时间增加 100 ms。

## 进阶：协作式调度的最坏延迟

非阻塞循环改善了平均响应，但**最坏延迟**仍等于所有任务一次执行时间之和。若某个任务里有一段 2 ms 的计算，整个系统的最坏延迟就至少 2 ms。

进阶做法是把长任务拆成状态机切片：

```c
switch (job.state) {
case STEP1: do_step1(); job.state = STEP2; break;
case STEP2: do_step2(); job.state = DONE;  break;
}
```

每轮循环只执行一步，单步耗时控制在几十微秒。这样即使不引入 RTOS，也能给出确定的响应时间上限。

## 常见坑

1. 在主循环里用长延时
2. 多个模块各维护自己的 tick
3. 中断里处理完整业务逻辑
4. 用多个 flag 组合出隐含状态
5. 状态机没有超时出口

## 自测题

> [!QUESTION] 裸机程序中为什么要避免阻塞延时？
> 阻塞会拖慢所有其他任务；应改为记录时间戳，由统一 tick 判断周期是否到达。

> [!QUESTION] 事件标志与状态机怎么配合？
> 中断只置事件标志，主循环根据当前状态消费事件并转移到下一状态，业务处理不再堆在中断里。

> [!QUESTION] 什么时候应该引入 RTOS？
> 需要抢占、任务隔离、队列/互斥、复杂同步，或要跑网络协议栈与文件系统时。

> [!QUESTION] 为什么判断周期要用 tick 差而不是相等？
> 中断延迟或偶尔漏拍时，相等判断会错过执行时机；差值判断只会在超过周期后补执行一次。
