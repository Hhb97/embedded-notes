---
level: 基础
tags: [调试, SWD, 逻辑分析仪, 示波器, 万用表]
summary: 嵌入式调试工具怎么配合：万用表查电源、逻辑分析仪查数字时序、示波器查边沿与模拟量、调试器查程序状态。
---

# 调试：仿真器、逻辑分析仪与示波器

> [!ABSTRACT] 一句话版本
> - 不同工具回答不同问题：万用表看“有没有电”，逻辑分析仪看“数字时序对不对”，示波器看“信号质量好不好”。
> - 调试器只能看到程序状态，看不到线路上的真实电平；硬件问题要靠仪器。
> - 先复现再定位：能稳定复现的问题，通常已经解决了一半。

## 一、调试四件套

| 工具 | 回答的问题 | 典型场景 |
| --- | --- | --- |
| 万用表 | 电压/通断对不对 | 电源、接地、断线 |
| 逻辑分析仪 | 多路数字信号的时序 | I2C/SPI/UART 协议 |
| 示波器 | 边沿、振铃、噪声 | 模拟信号、信号完整性 |
| 调试器 | 变量、调用栈、断点 | 程序逻辑、HardFault |

> [!TIP] 顺序别乱
> 现象是“完全没反应”时，先拿万用表，不要先打断点。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：按工具分层排查，先排除硬件再怀疑程序">
<text class="ts" x="380" y="24" text-anchor="middle">调试器看不到线路，仪器看不到变量</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="660" y="68" width="75" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="635" y1="91" x2="660" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">现象</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">板子没反应</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">万用表</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">电源 / 通断</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">逻辑分析仪</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">数字时序</text>
<text class="ts" x="585" y="82" text-anchor="middle" dominant-baseline="middle">示波器</text>
<text class="ts" x="585" y="101" text-anchor="middle" dominant-baseline="middle">边沿质量</text>
<text class="ts" x="697" y="82" text-anchor="middle" dominant-baseline="middle">调试器</text>
<text class="ts" x="697" y="101" text-anchor="middle" dominant-baseline="middle">程序状态</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">先电源、再时序、再信号质量、最后才是程序逻辑</text>
</svg>
<figcaption>图 1：按工具分层排查，先排除硬件再怀疑程序</figcaption>
</figure>

## 二、SWD 调试的坑

SWD 只需 SWCLK、SWDIO 与 GND（通常还要 VCC 参考）。常见问题：

- 程序里把 SWD 引脚复用成 GPIO，调试器连不上；
- 目标板供电不足，调试器检测不到芯片；
- NRST 被外部电路拉住，芯片一直复位。

解决思路：降低优化等级、保留调试接口、用「connect under reset」方式连接。

## 三、HardFault 怎么定位

HardFault 常见原因是栈溢出、数组越界、访问未初始化外设、非对齐访问。

步骤：

1. 在 HardFault 处理函数里打印或保存 LR/PC；
2. 用映射文件把 PC 对应到源码行；
3. 检查栈使用量与局部大数组；
4. 确认中断向量表与链接脚本一致。

## 四、让问题可复现

- 固定输入序列与时间基准；
- 用环形日志记录关键事件，不要只靠 `printf`；
- 保存失败时的外设寄存器快照；
- 关闭编译优化或用 `-Og` 复现，避免优化改变时序。

## 例子：定位一次 HardFault

在启动文件里找到 `HardFault_Handler`，改成：

```c
void HardFault_Handler(void) {
    __asm("tst lr, #4");
    __asm("ite eq");
    __asm("mrseq r0, msp");
    __asm("mrsne r0, psp");
    fault_dump(r0);       // 打印栈里的 PC / LR
    while (1);
}
```

拿到 PC 后，在 `.map` 文件里找到对应函数与地址区间。若 PC 落在 `malloc` 或 memcpy 附近，优先怀疑栈溢出与数组越界。

## 深化：printf 也会改变时序

- 串口打印本身耗时，可能让竞态条件消失，产生“加了打印就不复现”的假象。
- 用 GPIO 翻转 + 逻辑分析仪打点，对时序影响最小。
- 环形缓冲区记录事件，事后再导出，比实时打印更适合高实时系统。

> [!TIP] 先让问题稳定复现
> 偶发问题最消耗时间；把触发条件记录下来再动手改代码。

## 进阶：SWV/ITM 与无侵入追踪

`printf` 会改变时序，GPIO 打点只能看几个信号。Cortex-M 的 ITM/SWV 提供无侵入追踪：通过 SWO 引脚输出事件与变量，几乎不影响程序执行。

```c
ITM_SendChar('A');                 // 输出一个字符
```

配合逻辑分析仪或 SWV 查看器，能看到任务切换、中断进入/退出和时间戳。

更复杂的场景用 ETM 指令追踪，可以回放执行路径，但需要专用调试器。无论哪种方式，都先把 trace 时钟与引脚配置正确，否则看不到任何数据。

## 常见坑

1. 没量电源就怀疑代码
2. 把 SWD 引脚复用为普通 IO
3. 用 printf 定位高频竞态
4. HardFault 只看现象不看 PC/LR
5. 调试器连不上就反复换线

## 自测题

> [!QUESTION] 调试四件套分别回答什么问题？
> 万用表看电源通断，逻辑分析仪看数字时序，示波器看边沿与模拟质量，调试器看程序状态。

> [!QUESTION] SWD 连不上芯片常见原因有哪些？
> SWD 引脚被复用、目标板供电不足、NRST 被拉住；可尝试 connect under reset。

> [!QUESTION] HardFault 定位的第一步是什么？
> 在处理函数里保存或打印 LR/PC，再用映射文件定位到源码位置。

> [!QUESTION] 为什么 printf 可能让问题不复现？
> 打印本身耗时且改变执行时序，可能掩盖竞态条件；可用 GPIO 打点或环形日志替代。
