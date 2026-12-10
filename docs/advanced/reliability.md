---
level: 深入
tags: [实时性, EMC, 可靠性, 看门狗, 现场问题]
summary: 从能跑到稳定跑：最坏响应时间、中断延迟、EMC 布局要点与看门狗策略，以及现场问题怎么留下可分析的证据。
---

# 实时性、EMC 与可靠性

> [!ABSTRACT] 一句话版本
> - 实时性看的是**最坏响应时间**，不是平均速度；平均值漂亮但偶发卡顿的系统仍不可用。
> - EMC 问题大多来自布局、走线与未处理的悬空引脚，软件只能缓解不能根治。
> - 现场问题必须留下证据：时间戳、事件序号、版本与关键寄存器快照。

## 一、最坏响应时间

一个任务的响应时间 = 等待高优先级任务 + 自身执行 + 中断打扰。要测最坏值，而不是看平均。

测量方法：在任务开始翻转一个 GPIO，结束时翻转回来，用逻辑分析仪统计脉宽的最大值。

优化方向：缩短高优先级任务、把长计算拆成状态机、把搬运工作交给 DMA。

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：最坏响应时间由哪几段累加而成">
<text class="th" x="380" y="30" text-anchor="middle">最坏响应时间 = 这四段相加，不是只看执行时间</text>
<rect class="b3" x="60" y="70" width="130" height="44" rx="8"/>
<text class="ts" x="125" y="86" text-anchor="middle" dominant-baseline="middle">① 关中断期间</text>
<text class="ts" x="125" y="104" text-anchor="middle" dominant-baseline="middle">临界区最长多久</text>
<line class="la" x1="190" y1="92" x2="212" y2="92" marker-end="url(#arr-a)"/>
<rect class="b4" x="216" y="70" width="140" height="44" rx="8"/>
<text class="ts" x="286" y="86" text-anchor="middle" dominant-baseline="middle">② 更高优先级中断</text>
<text class="ts" x="286" y="104" text-anchor="middle" dominant-baseline="middle">它们先跑完</text>
<line class="la" x1="356" y1="92" x2="378" y2="92" marker-end="url(#arr-a)"/>
<rect class="b1" x="382" y="70" width="140" height="44" rx="8"/>
<text class="ts" x="452" y="86" text-anchor="middle" dominant-baseline="middle">③ 进出中断的开销</text>
<text class="ts" x="452" y="104" text-anchor="middle" dominant-baseline="middle">压栈、取向量</text>
<line class="la" x1="522" y1="92" x2="544" y2="92" marker-end="url(#arr-a)"/>
<rect class="b2" x="548" y="70" width="150" height="44" rx="8"/>
<text class="ts" x="623" y="86" text-anchor="middle" dominant-baseline="middle">④ 自己的处理时间</text>
<text class="ts" x="623" y="104" text-anchor="middle" dominant-baseline="middle">这才是大家会估的</text>
<text class="ta" x="380" y="142" text-anchor="middle">多数人只估了第 ④ 段，结果现场延迟是估算值的好几倍</text>
<rect class="bg" x="40" y="160" width="680" height="118" rx="9"/>
<text class="tb" x="380" y="182" text-anchor="middle" dominant-baseline="middle">所以优化要按段下手</text>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">① 缩短临界区：关中断只包住真正不可打断的几行</text>
<text class="ts" x="380" y="228" text-anchor="middle" dominant-baseline="middle">② 清点高优先级中断：别把不紧急的事放在高优先级</text>
<text class="ts" x="380" y="250" text-anchor="middle" dominant-baseline="middle">④ 长计算拆成状态机，搬运交给 DMA</text>
<text class="ts" x="380" y="270" text-anchor="middle" dominant-baseline="middle">测量：进中断翻转 GPIO，用逻辑分析仪统计脉宽最大值，而不是平均值</text>
</svg>
<figcaption>图 2：四段相加才是真正的响应时间。前三段看不见，却经常比第四段还长</figcaption>
</figure>

最坏响应时间不等于「这段代码跑多久」。它是四段相加，而**多数人只估了第四段**：

| 段 | 典型量级 | 怎么减小 |
| --- | --- | --- |
| ① 关中断期间 | 几微秒到几百微秒 | 临界区只包住真正不可打断的几行 |
| ② 更高优先级中断 | 取决于有几个、各多长 | 清点优先级，别把不急的事放高优先级 |
| ③ 进出中断开销 | 十几个时钟周期 | 基本动不了，知道有这一项即可 |
| ④ 自己的处理时间 | 大家都会估的那段 | 拆状态机、搬运交 DMA |

前三段看不见，却经常加起来比第四段还长。这就是为什么「代码明明只要 50 µs，实测延迟却有 300 µs」。

> [!IMPORTANT] 要统计最大值，不是平均值
> 在中断入口翻转一个空闲 GPIO、出口翻转回来，用逻辑分析仪跑够长时间，看**脉宽的最大值**。平均值在这里没有意义——实时性出问题的永远是那个最坏的尾巴，> 而它可能几万次里才出现一次。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：用 GPIO 打点测量最坏响应时间，平均值不能说明实时性">
<text class="ts" x="380" y="24" text-anchor="middle">可靠性是设计出来的，不是测出来的</text>
<rect class="b1" x="25" y="68" width="135" height="46" rx="9"/>
<rect class="b2" x="190" y="68" width="135" height="46" rx="9"/>
<rect class="b3" x="355" y="68" width="135" height="46" rx="9"/>
<rect class="b5" x="520" y="68" width="110" height="46" rx="9"/>
<rect class="b1" x="655" y="68" width="80" height="46" rx="9"/>
<line class="l" x1="160" y1="91" x2="190" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="325" y1="91" x2="355" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="490" y1="91" x2="520" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="630" y1="91" x2="655" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="92" y="82" text-anchor="middle" dominant-baseline="middle">任务就绪</text>
<text class="ts" x="92" y="101" text-anchor="middle" dominant-baseline="middle">事件触发</text>
<text class="ts" x="257" y="82" text-anchor="middle" dominant-baseline="middle">等待调度</text>
<text class="ts" x="257" y="101" text-anchor="middle" dominant-baseline="middle">高优先级占用</text>
<text class="ts" x="422" y="82" text-anchor="middle" dominant-baseline="middle">执行</text>
<text class="ts" x="422" y="101" text-anchor="middle" dominant-baseline="middle">中断打扰</text>
<text class="ts" x="575" y="82" text-anchor="middle" dominant-baseline="middle">完成</text>
<text class="ts" x="575" y="101" text-anchor="middle" dominant-baseline="middle">GPIO 打点</text>
<text class="ts" x="695" y="82" text-anchor="middle" dominant-baseline="middle">最坏值</text>
<text class="ts" x="695" y="101" text-anchor="middle" dominant-baseline="middle">逻辑分析仪</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">最坏响应时间 · EMC 布局 · 看门狗签到 · 现场证据</text>
</svg>
<figcaption>图 1：用 GPIO 打点测量最坏响应时间，平均值不能说明实时性</figcaption>
</figure>

## 二、中断延迟的来源

- 关中断的临界区过长；
- 高优先级中断本身的耗时；
- 总线竞争（DMA 与 CPU 同时访问内存）；
- Flash 等待周期与缓存未命中。

> [!NOTE] RTOS 不自动保证实时
> 调度策略只是工具。优先级设置不合理、临界区太长，RTOS 系统照样会错过时限。

## 三、EMC 布局要点

- 每个电源引脚就近放 0.1 uF 去耦，回流路径短；
- 晶振靠近芯片，下面不走其他信号；
- 未用 GPIO 设为模拟输入或明确上下拉；
- 长线串小电阻、加施密特触发或共模电感；
- 电机、继电器等感性负载加续流与吸收。

## 四、看门狗的正确姿势

看门狗不是“卡住就复位”的保险丝，而是系统健康证明。

- 多任务系统用签到表：关键任务都报告过才喂狗；
- 喂狗前检查 Critical 变量与通信心跳；
- 复位后记录原因与现场快照到备份寄存器，便于事后分析。

## 例子：用 GPIO 打点测最坏响应

在任务入口和出口各翻转一次 GPIO：

```c
task_entry: HAL_GPIO_WritePin(GPIOA, PIN, GPIO_PIN_SET);
            ... 任务主体 ...
            HAL_GPIO_WritePin(GPIOA, PIN, GPIO_PIN_RESET);
```

逻辑分析仪采集 10 秒，统计高电平宽度的最大值与 p99。若最大值远大于平均值，说明存在偶发阻塞。

常见的阻塞源：高优先级任务里有长临界区、`printf`、Flash 写入等待，以及低速总线超时。

## 深化：软件解决不了所有硬件问题

- 未加去耦或回流路径不合理造成的复位，改代码通常无效。
- 悬空输入会因噪声反复翻转，既增加功耗又干扰状态机。
- 现场证据要包含固件版本、复位原因、事件序号与关键变量快照。

> [!TIP] 看门狗是健康证明
> 只有在确认关键任务都正常完成后才喂狗，否则看门狗只是在掩盖故障。

## 进阶：FMEA 与现场证据链

可靠性设计从失效模式分析开始：列出每个环节的失效方式、影响与检测手段。

| 环节 | 失效模式 | 检测手段 |
| --- | --- | --- |
| 电源 | 欠压 / 纹波 | 电压监控 +  brownout 中断 |
| 通信 | 丢帧 / 错帧 | CRC + 序号 + 超时 |
| 存储 | 写坏 / 掉电 | 双备份 + CRC |
| 任务 | 卡死 / 超时 | 多任务签到 + 看门狗 |

现场证据链要能回答四个问题：跑的是哪版固件、什么时候发生的、当时关键变量是多少、之前发生过什么。把这些信息按环形缓冲存在备份 RAM 或 Flash 里，出事后再导出。

## 常见坑

1. 只看平均响应时间
2. 临界区里做长操作
3. 未用 GPIO 悬空
4. 晶振下方走信号线
5. 主循环无脑喂狗且不记录复位原因

## 自测题

> [!QUESTION] 实时性为什么看最坏响应时间而不是平均值？
> 偶发卡顿就可能导致控制失稳或通信超时，平均值无法反映这类风险。

> [!QUESTION] 如何测量任务的最坏响应时间？
> 任务开始时翻转 GPIO、结束时翻转回来，用逻辑分析仪统计脉宽最大值。

> [!QUESTION] EMC 布局有哪些基本要点？
> 电源就近去耦、缩短回流路径、晶振靠近芯片、未用引脚明确状态、长线串阻与感性负载吸收。

> [!QUESTION] 为什么多任务系统不能无脑喂狗？
> 某个任务卡住时主循环仍可能喂狗，掩盖故障；应让关键任务签到后再喂狗，并记录复位原因。
