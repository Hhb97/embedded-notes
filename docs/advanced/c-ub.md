---
level: 进阶
tags: [C 语言, 未定义行为, 整数提升, 对齐, 字节序]
summary: 整数提升、移位、有符号溢出、对齐填充、字节序、类型双关与优化：嵌入式 C 里「-O0 正常、-O2 出错」的根源。
---

# 嵌入式 C 的陷阱：整数提升、对齐、字节序与未定义行为

> [!ABSTRACT] 一句话版本
> - 窄整数先提升为 `int` 再运算，有符号与无符号混算时有符号一方转成无符号；多数「算出怪值」出在这里。
> - 有符号溢出、越界移位、类型双关违反别名规则都是未定义行为（UB），编译器可以假设它们不发生，`-O2` 才暴露。
> - 对齐、字节序、位域布局依赖平台：协议和寄存器一律用移位与掩码逐字节处理。

基础见 [嵌入式 C 语言必会](#/start/c-embedded)，栈与越界见 [内存、栈与堆优化](#/advanced/memory)，崩溃定位见 [HardFault 排查](#/tools/hardfault)。

## 一、整数提升与算术转换

比 `int` 窄的类型参与运算前，先提升为 `int`；两个操作数类型不同时，再按「常规算术转换」统一，有符号遇到同级无符号则转成无符号。

<figure class="fig">
<svg viewBox="0 0 760 120" class="dg" role="img" aria-label="图 1：uint8_t 相加与有符号无符号比较的转换链">
<rect class="b1" x="20" y="14" width="200" height="34" rx="8"/>
<rect class="b3" x="280" y="14" width="200" height="34" rx="8"/>
<rect class="b2" x="540" y="14" width="200" height="34" rx="8"/>
<line class="l" x1="220" y1="31" x2="280" y2="31" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="31" x2="540" y2="31" marker-end="url(#arr)"/>
<text class="ts" x="120" y="31" text-anchor="middle" dominant-baseline="middle">a=200, b=100 提升为 int</text>
<text class="ts" x="380" y="31" text-anchor="middle" dominant-baseline="middle">a + b = 300（int）</text>
<text class="ts" x="640" y="31" text-anchor="middle" dominant-baseline="middle">存回 uint8_t 得 44</text>
<rect class="b1" x="20" y="70" width="200" height="34" rx="8"/>
<rect class="b3" x="280" y="70" width="200" height="34" rx="8"/>
<rect class="b4" x="540" y="70" width="200" height="34" rx="8"/>
<line class="l" x1="220" y1="87" x2="280" y2="87" marker-end="url(#arr)"/>
<line class="l" x1="480" y1="87" x2="540" y2="87" marker-end="url(#arr)"/>
<text class="ts" x="120" y="87" text-anchor="middle" dominant-baseline="middle">int 的 -1 与 1u 比较</text>
<text class="ts" x="380" y="87" text-anchor="middle" dominant-baseline="middle">-1 转成 4294967295</text>
<text class="ts" x="640" y="87" text-anchor="middle" dominant-baseline="middle">-1 &lt; 1u 为假</text>
</svg>
<figcaption>图 1：上行 uint8_t 加法先变 int 再截断；下行有符号与无符号比较，负数被当成大正数（32 位 int 平台）</figcaption>
</figure>

- `uint8_t b = 0x0F;`：`~b` 是 `int` 的 `0xFFFFFFF0`，与 `0xF0` 比较为假，写 `(uint8_t)~b`。
- `uint16_t a = 0xFFFF, b = 0xFFFF;`：`a * b` 在 32 位 `int` 平台提升为 `int`，结果 4294836225 超过 2147483647，是**有符号溢出（UB）**；16 位 `int` 平台提升为 `unsigned int`，反而安全。
- 移位量不小于提升后类型宽度、或为负，是 UB；左移负数是 UB（C99/C11/C17），右移负数由实现定义。
- `1 << 31` 在 32 位 `int` 上把 1 移进符号位，结果不可表示；16 位 `int` 的 8051（Keil C51）上 `1 << 15` 同理、`1 << 16` 越界。位号可变时写 `1UL << n`。
- 16 位 `int` 上 `hi << 8`（`hi` 为 `uint8_t`）会超出 32767，应写 `((uint16_t)hi << 8) | lo`。C51 对 8 位运算的提升有编译选项，以所用编译器手册为准。

## 二、有符号溢出是 UB，无符号回绕有定义

无符号溢出按 2^N 取模，有定义；**有符号溢出是 UB**。编译器据此可以把 `int32_t` 的 `if (a + b < a)`（`b` 为正）当成恒假删掉，检查要在运算前做：`if (b > 0 && a > INT32_MAX - b)`。

毫秒计数 `uint32_t` 约 49.7 天回绕（2^32 ms），时间比较用「差值」而不是「大小」：

```c
bool expired(uint32_t now, uint32_t deadline) {
    return (int32_t)(now - deadline) >= 0;   // 要求间隔 < 2^31 tick（1 kHz 约 24.8 天）
}
```

超范围的 `uint32_t` 转 `int32_t` 是实现定义（常见工具链按补码取模，以编译器手册为准）；不依赖这点的写法是 `(uint32_t)(now - start) >= timeout`。

## 三、对齐、填充与 packed

编译器让每个成员落在自身大小整数倍的地址上，结构体总大小补齐到最大成员对齐的倍数。

<figure class="fig">
<svg viewBox="0 0 760 150" class="dg" role="img" aria-label="图 2：char、int、char 结构体的填充布局与重排后的布局">
<text class="ts" x="140" y="20" text-anchor="middle">0</text>
<text class="ts" x="300" y="20" text-anchor="middle">4</text>
<text class="ts" x="460" y="20" text-anchor="middle">8</text>
<text class="ts" x="20" y="47" text-anchor="start">原序 sizeof = 12</text>
<rect class="b2" x="140" y="30" width="40" height="34"/>
<rect class="bg" x="180" y="30" width="120" height="34"/>
<rect class="b1" x="300" y="30" width="160" height="34"/>
<rect class="b2" x="460" y="30" width="40" height="34"/>
<rect class="bg" x="500" y="30" width="120" height="34"/>
<text class="ts" x="160" y="47" text-anchor="middle" dominant-baseline="middle">a</text>
<text class="ts" x="240" y="47" text-anchor="middle" dominant-baseline="middle">填充 3 B</text>
<text class="ts" x="380" y="47" text-anchor="middle" dominant-baseline="middle">b：int（4 B）</text>
<text class="ts" x="480" y="47" text-anchor="middle" dominant-baseline="middle">c</text>
<text class="ts" x="560" y="47" text-anchor="middle" dominant-baseline="middle">填充 3 B</text>
<text class="ts" x="20" y="117" text-anchor="start">重排 sizeof = 8</text>
<text class="ts" x="140" y="90" text-anchor="middle">0</text>
<text class="ts" x="300" y="90" text-anchor="middle">4</text>
<rect class="b1" x="140" y="100" width="160" height="34"/>
<rect class="b2" x="300" y="100" width="40" height="34"/>
<rect class="b2" x="340" y="100" width="40" height="34"/>
<rect class="bg" x="380" y="100" width="80" height="34"/>
<text class="ts" x="220" y="117" text-anchor="middle" dominant-baseline="middle">b：int（4 B）</text>
<text class="ts" x="320" y="117" text-anchor="middle" dominant-baseline="middle">a</text>
<text class="ts" x="360" y="117" text-anchor="middle" dominant-baseline="middle">c</text>
<text class="ts" x="420" y="117" text-anchor="middle" dominant-baseline="middle">填充 2 B</text>
</svg>
<figcaption>图 2：32 位 ARM 上 char、int、char 占 12 字节，把 int 放最前则只要 8 字节（每格 1 字节）</figcaption>
</figure>

`__attribute__((packed))` 去掉填充，但成员可能落在未对齐地址。各内核对未对齐访问的反应不同（以所用芯片、内核手册为准）：

| 内核 | 单字 / 半字 LDR / STR 未对齐 | LDM / STM / LDRD / STRD 未对齐 |
| --- | --- | --- |
| Cortex-M0 / M0+ | HardFault | HardFault |
| Cortex-M3 / M4 | 默认允许但更慢；置位 `UNALIGN_TRP` 则 HardFault | 总是 HardFault |

通过 packed 成员访问时 GCC 会生成安全指令，但取地址赋给普通指针（`uint32_t *p = &pkt->len`）后编译器不再知道它未对齐，GCC 对此有警告。通信帧按字段逐字节解析，别用 packed 结构体覆盖缓冲区。

## 四、字节序与类型双关

Cortex-M 与 x86 通常为小端：`0x12345678` 在内存里从低地址起是 `78 56 34 12`；Keil C51 的多字节整数为大端：`12 34 56 78`；网络字节序也是大端。稳妥写法是**用移位拼装**，不用指针强转：

```c
static inline uint32_t get_be32(const uint8_t *p) {
    return ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16)
         | ((uint32_t)p[2] << 8) | p[3];
}
```

`*(uint32_t *)buf` 有两个问题：`buf` 可能未对齐，且违反别名规则：GCC 在 `-O2` 及以上默认开启 `-fstrict-aliasing`（以编译器手册为准），可认为 `float` 与 `uint32_t` 对象不重叠而重排读写。取浮点位型用 `memcpy(&u, &f, sizeof u)`，编译器通常把它优化成寄存器搬运；`union` 双关在 GCC 里受支持，但不如 `memcpy` 可移植。

## 五、其他高频陷阱

- **位域**的位序、分配单元、是否跨单元由实现定义，别映射寄存器或协议帧，用掩码与移位。
- **volatile**：`const volatile uint32_t *` 表示只读状态寄存器；它不保证原子性，也不是内存屏障。
- **未初始化局部变量**：值不确定，`-O0` 时恰好是 0，开优化才出错。
- **数组越界、栈溢出**：写 `buf[16]`（长度 16）会覆盖邻近变量或返回地址，表现为随机 HardFault。
- **数组形参**：`void f(uint8_t buf[16])` 里 `sizeof(buf)` 是指针大小（32 位 ARM 为 4）。
- **重叠拷贝**：源目的重叠时 `memcpy` 是 UB，要用 `memmove`。
- **负数除法**：C99 起向零截断，`-7 / 2 == -3`、`-7 % 2 == -1`，判奇数写 `x % 2 != 0`；`INT_MIN / -1` 是 UB。
- **浮点转整数**：值超出目标类型范围（或 NaN）是 UB，转换前先限幅。
- **printf 格式**：`uint32_t` 在常见 ARM 工具链上可能是 `unsigned long`，用 `PRIu32`（`<inttypes.h>`）；`int64_t` 配 `%d` 会让后续参数错位；精简 libc 对 `%lld`、`%f` 的支持以所用库为准。

## 六、防线：编译选项、MISRA 思路与工具

MISRA-C 的思路：硬件与协议数据用定宽类型；窄化转换显式强转；不写魔法数字；条件里不带副作用；不用位域、联合体做类型双关。编译器开 `-Wall -Wextra -Wconversion`；主机上跑单元测试加 `-fsanitize=undefined,address`，能抓移位越界、有符号溢出、数组越界。

## 例子：算结构体布局与 tick 回绕

**结构体**（32 位 ARM，`int` 对齐 4）：

```c
struct S  { char a; int b; char c; };   // a@0，填充 1..3，b@4，c@8，填充 9..11
struct S2 { int b; char a; char c; };   // b@0，a@4，c@5，填充 6..7
_Static_assert(offsetof(struct S, b) == 4 && sizeof(struct S) == 12, "S");
_Static_assert(sizeof(struct S2) == 8, "S2");
```

总大小补到 4 的倍数，是为了 `S arr[2]` 第二个元素的 `b` 仍然对齐。`packed` 版本：a@0、b@1、c@5，`sizeof` 为 6，`b` 在奇数地址，M0 上直接读会 HardFault。

**tick 回绕**：

```text
start = 0xFFFFFFF0（4294967280），timeout = 0x30（48）
deadline = start + 48 = 0x1_00000020 → 回绕成 0x00000020（32）
now = 0xFFFFFFFA：now - deadline = 0xFFFFFFDA → int32_t 为 -38 → 未到期（还差 38）
now = 0x00000025：now - deadline = 0x00000005 → 5 ≥ 0 → 到期（已晚 5）
错写 now >= deadline：now = 0xFFFFFFFA 时 4294967290 ≥ 32 为真，一开始就误判超时
```

## 深化：为什么 -O0 正常、-O2 出错

编译器只对符合标准的程序负责：看到 UB，它假设「这里不会发生」并据此删代码；看到非 `volatile` 变量，它假设「没人在背后改」，只读一次。

<figure class="fig">
<svg viewBox="0 0 760 136" class="dg" role="img" aria-label="图 3：同一段代码在 -O0 与 -O2 下的行为差异">
<text class="tb" x="315" y="18" text-anchor="middle">-O0</text>
<text class="tb" x="605" y="18" text-anchor="middle">-O2</text>
<text class="ts" x="20" y="57" text-anchor="start">空延时循环</text>
<rect class="b2" x="180" y="36" width="270" height="42" rx="8"/>
<rect class="b4" x="470" y="36" width="270" height="42" rx="8"/>
<text class="ts" x="315" y="57" text-anchor="middle" dominant-baseline="middle">每轮读写 i，约 11 ms（示意）</text>
<text class="ts" x="605" y="57" text-anchor="middle" dominant-baseline="middle">循环被整个删除，约 0 ms</text>
<text class="ts" x="20" y="105" text-anchor="start">while (!flag)</text>
<rect class="b2" x="180" y="84" width="270" height="42" rx="8"/>
<rect class="b4" x="470" y="84" width="270" height="42" rx="8"/>
<text class="ts" x="315" y="105" text-anchor="middle" dominant-baseline="middle">每轮重读 flag，中断后退出</text>
<text class="ts" x="605" y="105" text-anchor="middle" dominant-baseline="middle">只读一次存寄存器，死循环</text>
</svg>
<figcaption>图 3：循环体无可见副作用时 -O2 可删掉它；无 volatile 就只读一次（11 ms 为示意：每轮 8 周期、72 MHz、10 万次）</figcaption>
</figure>

延时用硬件定时器，别靠空循环。

| 现象 | 常见 C 层原因 |
| --- | --- |
| `-O0` 正常，`-O2` 卡死或结果错 | 缺 `volatile`；有符号溢出等 UB；违反别名规则 |
| 软件延时变成 0 | 空循环被优化删除 |
| 读结构体字段偶发 HardFault | 未对齐访问（packed、指针强转） |
| 51 与 STM32 互传多字节值颠倒 | 字节序不同，整块拷贝结构体 |
| 运行约 49.7 天后超时判断失灵 | tick 比较写成 `now >= deadline` |
| 打印的数值错位、乱码 | `printf` 格式与参数宽度不匹配 |
| 邻近变量被莫名改写 | 数组越界、栈溢出 |

## 常见坑

1. 对 `uint8_t` 取反、移位后直接与常量比较，忘了提升。
2. 有符号与无符号混比（`int i` 对 `size_t n`），负数变成巨大正数。
3. 超时判断写成 `now >= deadline`。
4. 结构体整块 `memcpy` 当通信帧，换平台就错。

## 自测题

> [!QUESTION] `uint8_t a = 200, b = 100; uint8_t c = a + b;`，`c` 是多少？`a + b > 255` 呢？
> `a + b` 提升为 `int`，值 300，`300 > 255` 为真；存回 `uint8_t` 取低 8 位，300 - 256 = 44。

> [!QUESTION] `now = 0xFFFFFFFA`，`deadline = 0x20`，为什么 `(int32_t)(now - deadline) >= 0` 判未到期，而 `now >= deadline` 判到期？
> 差值 `0xFFFFFFDA` 按 `int32_t` 是 -38，未到期（差 38 tick）；直接比较 4294967290 > 32，误判到期。

> [!QUESTION] `struct { char a; int b; char c; }` 在 32 位 ARM 上多大？怎么变成 8 字节？
> 12 字节（a@0，填充 3，b@4，c@8，填充 3）。改成 `int b; char a; char c;`：b@0、a@4、c@5，补 2 字节，共 8。

> [!QUESTION] 主循环 `while (!flag);` 在 `-O2` 下死循环、`-O0` 正常，为什么，怎么修？
> 循环里没有对 `flag` 的写，编译器假设它不变，只读一次放寄存器。声明 `volatile` 后每轮重新访问内存。
