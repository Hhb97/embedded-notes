---
level: 深入
tags: [STM32, 内存, 栈, 堆, 链接脚本]
summary: 嵌入式内存布局深入：链接脚本中的段、栈与堆如何分配、栈溢出怎么发现，以及 Swift 式“动态分配”为什么危险。
---

# 内存、栈与堆优化

> [!ABSTRACT] 一句话版本
> - 固件内存分 Flash 与 RAM：代码与常量在 Flash，全局变量、栈、堆在 RAM。
> - 栈溢出通常表现为随机 HardFault；用填充模式与高水位标记能提前发现。
> - 小 RAM 设备上优先静态分配，堆碎片化比桌面程序更致命。

## 一、看懂 map 文件

链接器生成的 `.map` 文件列出每个符号的地址与大小。重点关注：

- `text`：代码与常量；
- `data`：已初始化全局变量（上电从 Flash 拷贝到 RAM）；
- `bss`：未初始化全局变量；
- 栈与堆的起始地址与大小。

RAM 占用 = `data + bss + stack + heap`。只看编译输出的“RAM 占用”容易漏算栈。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：从链接脚本到 map 文件，内存问题必须靠数据定位">
<text class="ts" x="380" y="24" text-anchor="middle">RAM 不是“够用就行”，要算出最坏情况</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="660" y="68" width="75" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="635" y1="91" x2="660" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">Flash</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">代码 / const</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">data / bss</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">全局变量</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">栈</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">调用 / 中断</text>
<text class="ts" x="585" y="82" text-anchor="middle" dominant-baseline="middle">堆</text>
<text class="ts" x="585" y="101" text-anchor="middle" dominant-baseline="middle">malloc</text>
<text class="ts" x="697" y="82" text-anchor="middle" dominant-baseline="middle">map 文件</text>
<text class="ts" x="697" y="101" text-anchor="middle" dominant-baseline="middle">验收</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">栈高水位 · 堆碎片 · map 文件对比，是三个实用手段</text>
</svg>
<figcaption>图 1：从链接脚本到 map 文件，内存问题必须靠数据定位</figcaption>
</figure>

## 二、栈的两个风险

- **深度**：中断嵌套与递归调用会叠加栈帧。FreeRTOS 每个任务还有自己的栈。
- **大对象**：局部大数组、大结构体直接放栈上，几十 KB 就能打爆默认栈。

排查方法：启动时把栈区填充固定值，运行一段时间后检查还有多少未被改写的区域，估算栈高水位。

## 三、堆与碎片

`malloc/free` 反复分配不同大小块会产生碎片：总空闲空间够，但连续空间不够。

对策：

- 固定大小对象用内存池；
- 单次分配的生命周期明确，谁分配谁释放；
- 中断里禁止动态分配；
- 需要频繁变长缓冲时改用环形缓冲。

## 四、常量也要放对地方

大表、字库、图片数据默认可能进 RAM。用 `const` 明确放进 Flash，访问会慢一些但省 RAM。

> [!TIP] 用 map 文件验收
> 每次加功能后对比 map 文件，确认 RAM 增长符合预期，比等到现场复位再查省事得多。

## 例子：从 map 文件看栈空间

在 `.map` 中搜索 `STACK` 或 `__initial_sp`：

```text
0x20005000  __initial_sp
0x20002000  __heap_base
```

若 RAM 起始是 `0x20000000`，则说明栈从 0x20005000 向下增长，堆从 0x20002000 向上增长，中间约 12 KB 可用。

验证栈高水位：启动前把栈区填 `0xA5`，运行复杂场景后检查还有多少连续 `0xA5`，剩余部分就是从未用到的栈空间。

## 深化：编译输出不等于全部 RAM

- 编译信息里的 RAM 占用通常只算 data+bss，不含栈和堆。
- FreeRTOS 任务栈是运行时从堆里分配的，配置不足会在任务切换时崩溃。
- 局部变量与编译器优化有关，-O0 与 -Os 的栈使用差异可能很大。

> [!TIP] 大数组先改 static
> 把大局部数组改成 static 或全局，能立刻降低栈压力，但要考虑并发可重入性。

## 进阶：栈保护与 HardFault 现场

Cortex-M 可以开启栈保护：在栈底写入幻数（canary），周期检查是否被改写。FreeRTOS 提供 `uxTaskGetStackHighWaterMark()`，返回任务运行以来最小剩余栈空间。

更系统的做法是在链接脚本里给栈后加一段 MPU 保护区域，越界访问立即触发 MemManage 异常，而不是悄悄破坏相邻变量。

HardFault 处理函数中要保存 R0-R3、R12、LR、PC、xPSR 到备份寄存器，再复位。下次启动读出这些值，配合 map 文件就能定位现场问题。

## 常见坑

1. 局部开几 KB 大数组
2. 中断里 malloc
3. 忽略 map 文件里的栈地址
4. 大常量表没加 const
5. FreeRTOS 任务栈照抄例程

## 自测题

> [!QUESTION] 嵌入式固件的 RAM 占用包含哪些部分？
> data、bss、栈与堆；编译输出常只给 data+bss，栈和堆要单独估算。

> [!QUESTION] 栈溢出通常怎么发现？
> 启动时填充栈区固定模式，运行后检查未改写区域估算高水位；随机 HardFault 也是常见信号。

> [!QUESTION] 为什么小 RAM 设备要少用 malloc？
> 反复分配不同大小会碎片化，总空闲空间够也可能分配失败；中断里分配尤其危险。

> [!QUESTION] 为什么大常量表要加 const？
> const 数据通常放 Flash，能显著降低 RAM 占用，代价是访问速度略慢。
