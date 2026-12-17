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
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：阻塞延时与时间戳轮询在同一条时间轴上的差别">
<text class="th" x="380" y="30" text-anchor="middle">一个 delay 能把整条主循环拖垮</text>
<text class="ts" x="40" y="84" dominant-baseline="middle">阻塞写法</text>
<rect class="b2" x="140" y="66" width="60" height="34" rx="6"/>
<text class="ts" x="170" y="83" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b4" x="200" y="66" width="340" height="34" rx="6"/>
<text class="ts" x="370" y="83" text-anchor="middle" dominant-baseline="middle">delay_ms(100) 什么都不干</text>
<rect class="b2" x="540" y="66" width="60" height="34" rx="6"/>
<text class="ts" x="570" y="83" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b2" x="600" y="66" width="60" height="34" rx="6"/>
<text class="ts" x="630" y="83" text-anchor="middle" dominant-baseline="middle">串口</text>
<text class="ta" x="370" y="118" text-anchor="middle">这 100 ms 里按键按了也看不到，串口来了也接不住</text>
<text class="ts" x="40" y="174" dominant-baseline="middle">时间戳写法</text>
<rect class="b2" x="140" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="166" y="173" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b1" x="196" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="222" y="173" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b3" x="252" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="278" y="173" text-anchor="middle" dominant-baseline="middle">串口</text>
<rect class="b2" x="308" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="334" y="173" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b1" x="364" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="390" y="173" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b3" x="420" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="446" y="173" text-anchor="middle" dominant-baseline="middle">串口</text>
<rect class="b2" x="476" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="502" y="173" text-anchor="middle" dominant-baseline="middle">按键</text>
<rect class="b1" x="532" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="558" y="173" text-anchor="middle" dominant-baseline="middle">显示</text>
<rect class="b3" x="588" y="156" width="52" height="34" rx="6"/>
<text class="ts" x="614" y="173" text-anchor="middle" dominant-baseline="middle">串口</text>
<text class="ta" x="390" y="208" text-anchor="middle">每一轮都很短，三件事看起来就是同时在跑</text>
<rect class="bg" x="40" y="236" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="254" text-anchor="middle" dominant-baseline="middle">改法只有一句：把「等 100 ms」换成「看看够不够 100 ms 了」</text>
<text class="ts" x="380" y="272" text-anchor="middle" dominant-baseline="middle">主循环一轮的时间决定了系统的响应上限——任何一个阻塞都会写进这个数</text>
</svg>
<figcaption>图 2：两种写法做的事一样多，差别只在主循环一轮要跑多久</figcaption>
</figure>

两种写法做的事情一样多，差别只在**主循环一轮要跑多久**。上面那条时间轴里，`delay_ms(100)` 把一轮拉长到 100 ms 以上，于是：按键在这段时间里按下又松开，程序完全不知道；串口来了几十个字节，缓冲区满了就丢。

**主循环一轮的最长时间，就是整个系统的响应上限。** 这个数值得专门测一下：在循环开头翻转一个空闲 IO，用示波器量它的周期，最慢的那一轮一目了然。一般要控制在 10 ms 以内，按键和显示才跟手。

> [!TIP] 时间戳比较要防回绕
> `if (tick_ms - last >= 10)` 这种写法是对的——无符号数做减法，`tick_ms` 回绕时差值依然正确。写成 `if (tick_ms >= last + 10)` 就会在回绕时出错，现象是「连续跑了几十天之后某个任务不动了」。这类 bug 在实验室基本测不出来。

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

## 延伸阅读

- [中断服务程序设计：共享数据、临界区与竞态](#/rtos/isr-design)：volatile 不够用的原因、临界区与无锁方案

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
