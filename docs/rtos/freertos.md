---
level: 进阶
tags: [FreeRTOS, 任务, 调度, 队列, 优先级反转]
summary: FreeRTOS 的任务、调度与同步：优先级怎么定、队列与信号量怎么选，以及优先级反转为什么必须处理。
---

# FreeRTOS：任务、同步与优先级反转

> [!ABSTRACT] 一句话版本
> - 任务是独立的执行流，调度器按优先级决定谁运行；高优先级任务就绪时会抢占低优先级。
> - 队列传数据、信号量传事件、互斥量保护共享资源；三者不可混用。
> - 优先级反转是高任务等低任务、低任务又被中任务抢占；互斥量的优先级继承是常见解法。

## 一、任务与栈

每个任务有自己的栈，创建时指定栈深度（单位通常是 word）。栈太小会溢出，表现是随机复位或 HardFault。

```c
xTaskCreate(sensor_task, "sensor", 256, NULL, 3, NULL);
```

优先级数值越大优先级越高（FreeRTOS 约定）。高优先级任务如果一直就绪，低优先级任务会饿死。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：优先级反转的链条与优先级继承的介入点">
<text class="ts" x="380" y="24" text-anchor="middle">抢占带来实时性，也带来新的复杂度</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="105" height="46" rx="9"/>
<rect class="b1" x="665" y="68" width="70" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="640" y1="91" x2="665" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">高优先级任务</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">等待互斥量</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">中优先级任务</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">抢占低任务</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">低优先级任务</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">持有互斥量</text>
<text class="ts" x="587" y="82" text-anchor="middle" dominant-baseline="middle">优先级继承</text>
<text class="ts" x="587" y="101" text-anchor="middle" dominant-baseline="middle">临时提升低任务</text>
<text class="ts" x="700" y="82" text-anchor="middle" dominant-baseline="middle">解除阻塞</text>
<text class="ts" x="700" y="101" text-anchor="middle" dominant-baseline="middle">高任务继续</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">队列传数据 · 信号量传事件 · 互斥量护资源</text>
</svg>
<figcaption>图 1：优先级反转的链条与优先级继承的介入点</figcaption>
</figure>

## 二、同步原语怎么选

| 原语 | 传什么 | 适合 |
| --- | --- | --- |
| 队列 | 数据副本 | 传感器采样值、串口帧 |
| 二值信号量 | 事件通知 | “按键按下了” |
| 计数信号量 | 计数事件 | 累计若干次中断 |
| 互斥量 | 共享资源保护 | I2C 总线、显示屏 |

> [!WARNING] 中断里要用 FromISR 版本
> 在 ISR 中调用 `xQueueSend()` 而不是 `xQueueSendFromISR()`，会导致调度器状态错误甚至崩溃。

## 三、优先级反转

典型场景：低优先级任务持有互斥量访问 I2C，高优先级任务就绪后等待该互斥量；中等优先级任务抢占了低任务，导致高任务间接等中任务。

解法：

- 使用带**优先级继承**的互斥量（`xSemaphoreCreateMutex()`）；
- 缩短临界区，不要在持锁时做耗时操作；
- 用队列把资源访问收敛到一个任务，彻底避免多任务抢锁。

<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：优先级反转的发生过程与优先级继承的修复效果">
<text class="th" x="380" y="30" text-anchor="middle">优先级反转：高任务被中任务间接挡住</text>
<text class="ts" x="40" y="80" dominant-baseline="middle">无继承</text>
<rect class="b1" x="130" y="62" width="110" height="32" rx="6"/>
<text class="ts" x="185" y="78" text-anchor="middle" dominant-baseline="middle">低：拿到锁</text>
<rect class="b3" x="240" y="62" width="200" height="32" rx="6"/>
<text class="ts" x="340" y="78" text-anchor="middle" dominant-baseline="middle">中：抢占，长时间占 CPU</text>
<rect class="b1" x="440" y="62" width="90" height="32" rx="6"/>
<text class="ts" x="485" y="78" text-anchor="middle" dominant-baseline="middle">低：放锁</text>
<rect class="b4" x="530" y="62" width="130" height="32" rx="6"/>
<text class="ts" x="595" y="78" text-anchor="middle" dominant-baseline="middle">高：终于能跑</text>
<line class="ld" x1="240" y1="52" x2="240" y2="104"/>
<text class="ta" x="240" y="44" text-anchor="middle">高任务在这里就绪了</text>
<text class="ts" x="400" y="120" text-anchor="middle">高任务白等了整整一个中任务的时间</text>
<text class="ts" x="40" y="180" dominant-baseline="middle">有继承</text>
<rect class="b1" x="130" y="162" width="110" height="32" rx="6"/>
<text class="ts" x="185" y="178" text-anchor="middle" dominant-baseline="middle">低：拿到锁</text>
<rect class="b2" x="240" y="162" width="150" height="32" rx="6"/>
<text class="ts" x="315" y="178" text-anchor="middle" dominant-baseline="middle">低：临时升到高优先级</text>
<rect class="b4" x="390" y="162" width="130" height="32" rx="6"/>
<text class="ts" x="455" y="178" text-anchor="middle" dominant-baseline="middle">高：拿到锁开跑</text>
<rect class="b3" x="520" y="162" width="140" height="32" rx="6"/>
<text class="ts" x="590" y="178" text-anchor="middle" dominant-baseline="middle">中：这时才轮到它</text>
<line class="ld" x1="240" y1="152" x2="240" y2="204"/>
<text class="ts" x="400" y="220" text-anchor="middle">低任务被「顶」上去，中任务抢不走，锁很快就还回来了</text>
<rect class="bg" x="40" y="248" width="680" height="62" rx="9"/>
<text class="ts" x="380" y="266" text-anchor="middle" dominant-baseline="middle">用 xSemaphoreCreateMutex() 而不是 Binary Semaphore，才有优先级继承</text>
<text class="ts" x="380" y="284" text-anchor="middle" dominant-baseline="middle">继承只是兜底：真正的解法是缩短临界区，持锁时绝不做耗时操作</text>
<text class="ts" x="380" y="302" text-anchor="middle" dominant-baseline="middle">更彻底的办法是把资源收敛到一个任务，别人通过队列请求，根本不抢锁</text>
</svg>
<figcaption>图 2：同样三个任务，有没有优先级继承，高优先级任务的延迟差一整个中任务</figcaption>
</figure>

它叫「反转」，是因为结果看起来像优先级被颠倒了：**高优先级任务实际上在等一个和它毫无关系的中优先级任务**。低任务拿着锁，高任务等锁，而中任务既不碰锁也不理会高任务，就这么一直占着 CPU。

优先级继承的做法是：高任务来等锁时，**把持锁的低任务临时提到同样的优先级**。这样中任务抢不走 CPU，低任务很快跑完临界区把锁还出来，高任务的等待就被压缩成「一个临界区」的长度。

> [!WARNING] 只有 Mutex 有继承，二值信号量没有
> FreeRTOS 里 `xSemaphoreCreateBinary()` 和 `xSemaphoreCreateMutex()` 用起来几乎一样，但只有后者带优先级继承。拿二值信号量当互斥锁使，代码能跑，反转照样发生——而且只在特定时序下才出现，极难复现。

不过继承只是**兜底**，不是解法。真正该做的是两件事：

1. **缩短临界区**。持锁时只做必要的几行，绝不在里面打印日志、延时，或者去等另一个锁。
2. **收敛资源**。让一个任务独占 I2C，其他任务通过队列发请求——没有竞争就没有反转，顺带也解决了总线的并发访问问题。

第 2 条在实践中最省心：少一类锁，就少一整类难复现的时序 bug。

## 四、时间与节拍

FreeRTOS 的 `configTICK_RATE_HZ` 决定系统节拍，常见 1000 Hz。`vTaskDelay(pdMS_TO_TICKS(10))` 是相对延时，会因调度抖动累积误差。

周期性任务用 `xTaskGetTickCount()` 记录目标时刻，计算绝对延时，能避免漂移。

## 例子：传感器任务通过队列发数据

```c
QueueHandle_t q = xQueueCreate(8, sizeof(uint16_t));

void sensor_task(void *arg) {
    uint16_t v;
    for (;;) {
        v = read_sensor();
        xQueueSend(q, &v, pdMS_TO_TICKS(10));
        vTaskDelay(pdMS_TO_TICKS(100));
    }
}

void report_task(void *arg) {
    uint16_t v;
    for (;;) {
        if (xQueueReceive(q, &v, pdMS_TO_TICKS(1000)) == pdTRUE) {
            printf("value=%u\r\n", v);
        }
    }
}
```

队列深度 8 足够吸收短时突发；若持续丢数据，说明上报任务处理太慢，应提高优先级或降低采样率。

## 深化：临界区不是越长越安全

- 关中断或持锁时间越长，系统最坏响应时间越差。
- 互斥量必须在所有路径上都释放，包括错误分支；用超时获取避免死锁。
- 中断里不能申请互斥量，只能给出事件通知。

> [!TIP] 任务划分看“变化原因”
> 不同触发源、不同周期、不同实时性要求的逻辑，通常应该拆成不同任务。

## 进阶：死锁检测与零拷贝队列

FreeRTOS 的互斥量支持优先级继承，但不能检测死锁。工程上靠两条纪律：

- 所有获取互斥量都用超时，不用 `portMAX_DELAY`；
- 固定加锁顺序，嵌套锁必须在设计阶段排序。

队列默认传值拷贝，大帧拷贝昂贵。改传指针时要注意生命周期：发送方不能释放缓冲区，通常由接收方处理完后释放，或用内存池管理。

`vTaskSuspendAll()` 会关闭调度但不关中断，适合短时间保护共享数据；比 `taskENTER_CRITICAL()` 影响小，但不能在里面对抗中断。

## 延伸阅读

- [FreeRTOS 通信深入：队列、信号量、互斥量与任务通知](#/rtos/rtos-ipc)：ISR 到任务的通道怎么选、优先级继承
- [中断服务程序设计：共享数据、临界区与竞态](#/rtos/isr-design)：volatile 不够用的原因、临界区与无锁方案

## 常见坑

1. 在 ISR 里调用非 FromISR API
2. 用信号量传数据导致数据被覆盖
3. 互斥量没有在所有路径释放
4. 所有任务都设成最高优先级
5. 高优先级任务里做长阻塞

## 自测题

> [!QUESTION] FreeRTOS 中队列与信号量怎么选？
> 队列传数据副本，适合采样值或帧；信号量传事件，二值通知一次发生，计数累计多次。

> [!QUESTION] 什么是优先级反转？
> 高优先级任务等待低任务持有的资源，而低任务又被中任务抢占，导致高任务间接等待中任务。

> [!QUESTION] 优先级继承解决什么问题？
> 临时把持锁的低任务提升到等待者优先级，让它尽快释放资源，缩短反转持续时间。

> [!QUESTION] 在中断中为什么必须用 FromISR 版本 API？
> 普通 API 可能触发阻塞或调度器操作，在 ISR 上下文中会破坏调度状态。
