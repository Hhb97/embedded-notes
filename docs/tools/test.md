---
level: 进阶
tags: [单元测试, 主机测试, HIL, 硬件在环, CI, 覆盖率, 静态分析]
summary: 让固件可测试的分层方法、主机上跑单元测试的最小框架、CI 自动化、模拟器的取舍、硬件在环测试台与故障注入，以及固件测试金字塔。
---

# 嵌入式单元测试与硬件在环

> [!ABSTRACT] 一句话版本
> - 固件难测不是因为「嵌入式」，而是逻辑和硬件缠在一起：把纯逻辑拆出来，就能在 PC 上秒级跑测试。
> - 测试金字塔：大量主机单元测试 + 少量模拟器集成测试 + 精简的硬件在环（HIL）冒烟测试，越往上越慢越贵。
> - 自动化判定靠退出码和串口输出比对：能让 CI 红灯的测试才有价值。

## 一、为什么固件难测

- 依赖硬件：读寄存器、等中断，在 PC 上根本编译不过；
- 依赖时间与并发：延时、定时器、中断抢占，现象不可复现；
- 交叉编译 + 烧录周期长：改一行代码、下载、复位、看串口，一轮一两分钟；
- 目标板资源小：塞不下测试框架；
- 习惯：「接上板子看现象」成了唯一的验证手段，回归全靠人眼。

对策不是放弃测试，而是**让大部分代码不需要硬件就能跑**。

## 二、分层与测试接缝

把代码分成四层，层间只通过头文件接口通信：

<figure class="fig">
<svg viewBox="0 0 760 340" class="dg" role="img" aria-label="图 1：固件分层与测试接缝，业务逻辑与 HAL 接口之间可替换成假实现">
<rect class="b1" x="40" y="36" width="340" height="40" rx="8"/>
<text class="t" x="210" y="56" text-anchor="middle" dominant-baseline="middle">应用层：main、任务调度、状态机</text>
<rect class="b2" x="40" y="90" width="340" height="40" rx="8"/>
<text class="t" x="210" y="110" text-anchor="middle" dominant-baseline="middle">业务逻辑：协议解析、PID、CRC（纯 C）</text>
<line class="ld" x1="30" y1="137" x2="420" y2="137"/>
<text class="ta" x="430" y="137" text-anchor="start" dominant-baseline="middle">测试接缝（seam）</text>
<rect class="b3" x="40" y="144" width="340" height="40" rx="8"/>
<text class="t" x="210" y="164" text-anchor="middle" dominant-baseline="middle">HAL 接口：函数指针 / 头文件声明</text>
<rect class="b4" x="40" y="198" width="340" height="40" rx="8"/>
<text class="t" x="210" y="218" text-anchor="middle" dominant-baseline="middle">真实驱动：HAL 库 / 寄存器</text>
<rect class="b" x="40" y="252" width="340" height="40" rx="8"/>
<text class="t" x="210" y="272" text-anchor="middle" dominant-baseline="middle">硬件：MCU 外设、传感器、屏幕</text>
<rect class="b5" x="450" y="150" width="280" height="34" rx="8"/>
<text class="t" x="590" y="167" text-anchor="middle" dominant-baseline="middle">Fake HAL：预设返回值、记录调用</text>
<rect class="b4" x="450" y="204" width="280" height="34" rx="8"/>
<text class="t" x="590" y="221" text-anchor="middle" dominant-baseline="middle">板上：链接真实驱动</text>
<line class="l" x1="380" y1="164" x2="450" y2="167" marker-end="url(#arr)"/>
<line class="l" x1="380" y1="170" x2="450" y2="218" marker-end="url(#arr)"/>
<text class="ts" x="590" y="130" text-anchor="middle" dominant-baseline="middle">PC 上编译，gcc + 断言</text>
<rect class="bg" x="20" y="304" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="317" text-anchor="middle" dominant-baseline="middle">被测对象放在接缝上方：同一份业务代码，在 PC 上接假 HAL，在板上接真驱动</text>
</svg>
<figcaption>图 1：固件分层与测试接缝，业务逻辑与 HAL 接口之间可替换成假实现</figcaption>
</figure>

接缝最朴素的做法是**依赖注入**：业务逻辑不直接调 `HAL_ADC_GetValue()`，而是通过结构体里的函数指针拿数据。

```c
typedef struct {
    uint16_t (*adc_read)(void);        /* 返回 12 位原始值 */
    void     (*relay_set)(int on);
    uint32_t (*now_ms)(void);
} hal_if_t;

/* 业务逻辑：超温（>60.0 度，原始值换算）就吸合继电器，带 2 度回差 */
void alarm_step(const hal_if_t *hal, int *latched) {
    int t10 = (int)hal->adc_read() * 3300 / 4095;  /* 示意：10 mV/度，1 mV 即 0.1 度 */
    if (t10 > 600)      *latched = 1;
    else if (t10 < 580) *latched = 0;
    hal->relay_set(*latched);
}
```

板上传入指向真实驱动的结构体，测试里传入返回预设值的假函数，不用接任何硬件就能验证回差逻辑。

## 三、在主机上跑单元测试

最小自制框架只要两个宏加一个退出码，足够起步：

```c
#include <stdio.h>
static int g_run, g_fail;
#define CHECK_EQ(a, b) do { long _a = (long)(a), _b = (long)(b); g_run++; \
    if (_a != _b) { g_fail++; printf("FAIL %s:%d  %ld != %ld\n", \
                    __FILE__, __LINE__, _a, _b); } } while (0)

static uint16_t fake_adc_val;
static int      relay_state;
static uint16_t fake_adc(void) { return fake_adc_val; }
static void     fake_relay(int on) { relay_state = on; }

int main(void) {
    hal_if_t hal = { fake_adc, fake_relay, 0 };
    int latched = 0;
    fake_adc_val = 700;  /* 564 mV = 56.4 度 */
    alarm_step(&hal, &latched); CHECK_EQ(relay_state, 0);
    fake_adc_val = 760;  /* 612 mV = 61.2 度 */
    alarm_step(&hal, &latched);               CHECK_EQ(relay_state, 1);
    fake_adc_val = 730;  /* 588 mV = 58.8 度，回差区间保持吸合 */
    alarm_step(&hal, &latched);               CHECK_EQ(relay_state, 1);
    CHECK_EQ(crc16_modbus((const uint8_t *)"123456789", 9), 0x4B37);   /* 标准校验值 */
    printf("%d checks, %d failed\n", g_run, g_fail);
    return g_fail != 0;                       /* 退出码非零，CI 就红灯 */
}
```

编译运行：`gcc -Wall -Wextra -Isrc -o t test_main.c src/*.c && ./t`。

要更正规就用 **Unity**（轻量 C 测试框架：`TEST_ASSERT_EQUAL_UINT16`、`RUN_TEST`、`UNITY_BEGIN/UNITY_END`）；需要伪造对外依赖时搭配 **CMock**，它能读头文件自动生成 mock，可以断言「某函数被以某参数调用一次」。

> [!TIP] 先测「好测的」
> CRC、环形缓冲区、协议解析、PID、滤波、状态机，这些纯算法最容易测，也最容易出隐藏 bug（回绕、边界、溢出）。例如对 [环形缓冲区与生产者-消费者](#/rtos/ringbuffer) 的实现，在主机上写一个 `__DMB()` 空桩，就能测 256 字节满、第 257 个字节被丢弃且 `drops==1`、下标回绕的顺序性。

## 四、CI、覆盖率与静态分析

把主机测试放进 GitHub Actions，每次提交自动跑：

```yaml
name: firmware-ci
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y cppcheck gcc-arm-none-eabi
      - run: make test                     # 主机单元测试
      - run: cppcheck --enable=warning,style --error-exitcode=1 src/
      - run: make firmware                 # 交叉编译，确认目标板能编过
```

- **覆盖率**：主机上用 `gcc --coverage -O0` 编译，运行后 `gcov crc16.c` 看哪些行和分支没被测到。目标不是 100%，而是看清「哪些错误分支从没跑过」；
- **编译告警**：开 `-Wall -Wextra`，把告警当错误（`-Werror`），能提前抓到未初始化变量、符号比较、漏掉的 `return`；
- **静态分析**：`cppcheck` 查数组越界、空指针、未使用变量，误报可用注释抑制，但要写原因。

## 五、模拟器：QEMU、Renode 与 Proteus

| 工具 | 擅长 | 不擅长 |
| --- | --- | --- |
| QEMU | 跑 Cortex-M 内核指令，验证启动与纯 CPU 逻辑；开源免费 | 外设模型少，STM32 具体外设覆盖有限，时序不精确 |
| Renode | 整个 SoC 与外设建模、多节点联网仿真、脚本化自动测试（可接 Robot Framework） | 需要平台描述；具体芯片支持以官方列表为准 |
| Proteus | 51 和部分 MCU 加外围元件的可视化演示，教学方便 | 时序和模拟特性不可信，不适合做回归 |

结论：模拟器可以**不插板子**验证启动、通信栈和状态机，但一涉及真实时序、模拟信号、电源、噪声就不可信，不能替代板上测试。

## 六、硬件在环（HIL）与故障注入

HIL 是让真实板子接在一台可编程的「测试台」上，由 PC 脚本自动给激励、读响应、判定通过：

<figure class="fig">
<svg viewBox="0 0 760 360" class="dg" role="img" aria-label="图 2：硬件在环测试台，PC 通过串口、电源控制、信号激励与逻辑分析仪操作被测板">
<rect class="b1" x="40" y="110" width="190" height="60" rx="9"/>
<text class="t" x="135" y="132" text-anchor="middle" dominant-baseline="middle">PC：pytest</text>
<text class="ts" x="135" y="152" text-anchor="middle" dominant-baseline="middle">pyserial · 判定通过/失败</text>
<rect class="b2" x="330" y="110" width="150" height="60" rx="9"/>
<text class="t" x="405" y="132" text-anchor="middle" dominant-baseline="middle">被测板 DUT</text>
<text class="ts" x="405" y="152" text-anchor="middle" dominant-baseline="middle">真实固件</text>
<rect class="b3" x="330" y="20" width="150" height="44" rx="9"/>
<text class="ts" x="405" y="42" text-anchor="middle" dominant-baseline="middle">可编程电源 / 继电器</text>
<rect class="b5" x="330" y="210" width="150" height="44" rx="9"/>
<text class="ts" x="405" y="232" text-anchor="middle" dominant-baseline="middle">DAC / GPIO 激励</text>
<rect class="b4" x="580" y="110" width="150" height="60" rx="9"/>
<text class="ts" x="655" y="132" text-anchor="middle" dominant-baseline="middle">逻辑分析仪 / 万用表</text>
<text class="ts" x="655" y="152" text-anchor="middle" dominant-baseline="middle">采集 DUT 输出</text>
<rect class="b" x="580" y="20" width="150" height="44" rx="9"/>
<text class="ts" x="655" y="42" text-anchor="middle" dominant-baseline="middle">SWD 烧录 / 复位</text>
<line class="l" x1="230" y1="130" x2="330" y2="130" marker-end="url(#arr)"/>
<line class="l" x1="330" y1="152" x2="230" y2="152" marker-end="url(#arr)"/>
<text class="ts" x="280" y="118" text-anchor="middle" dominant-baseline="middle">串口命令/日志</text>
<line class="l" x1="135" y1="110" x2="135" y2="42"/>
<line class="l" x1="135" y1="42" x2="330" y2="42" marker-end="url(#arr)"/>
<line class="l" x1="405" y1="64" x2="405" y2="110" marker-end="url(#arr)"/>
<text class="ts" x="456" y="90" text-anchor="middle" dominant-baseline="middle">VCC 通断/跌落</text>
<line class="l" x1="135" y1="170" x2="135" y2="232"/>
<line class="l" x1="135" y1="232" x2="330" y2="232" marker-end="url(#arr)"/>
<line class="l" x1="405" y1="210" x2="405" y2="170" marker-end="url(#arr)"/>
<text class="ts" x="460" y="190" text-anchor="middle" dominant-baseline="middle">传感器输入</text>
<line class="l" x1="480" y1="140" x2="580" y2="140" marker-end="url(#arr)"/>
<line class="l" x1="580" y1="42" x2="480" y2="110" marker-end="url(#arr)"/>
<line class="ld" x1="655" y1="170" x2="655" y2="300"/>
<line class="ld" x1="655" y1="300" x2="60" y2="300"/>
<line class="ld" x1="60" y1="300" x2="60" y2="172" marker-end="url(#arr)"/>
<text class="ts" x="360" y="290" text-anchor="middle" dominant-baseline="middle">测量结果经 USB 回到 PC</text>
<rect class="bg" x="20" y="322" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="335" text-anchor="middle" dominant-baseline="middle">脚本流程：烧录 → 上电 → 发命令 → 比对输出 → 断电，自动判定通过或失败</text>
</svg>
<figcaption>图 2：HIL 测试台，PC 脚本同时控制电源、激励、串口与测量，被测板跑真实固件</figcaption>
</figure>

最小的 HIL 就是「串口 + 继电器」，用 Python 脚本跑（`pip install pyserial pytest`）：

```python
import serial, time
ser = serial.Serial("COM5", 115200, timeout=1)   # 端口号按实际填写

def cmd(line):
    ser.reset_input_buffer()
    ser.write((line + "\n").encode())
    return ser.readline().decode().strip()

def test_version():                       # 命令字由你的固件自行定义
    assert cmd("VER?").startswith("FW 1.")

def test_pwm_set():
    assert cmd("PWM 50") == "OK"
    assert abs(float(cmd("PWM?")) - 50.0) < 0.5
```

**故障注入**：专门制造平时碰不到的坏情况，验证固件不崩：串口中间插入乱码和截断帧；传感器输入拉到量程两端或断线；在写 Flash 或写 SD 卡的瞬间用继电器切电源（验证掉电恢复，见 [数据采集器：SD 卡、RTC 与掉电保护](#/project/data-logger)）；电源缓降触发欠压复位；主循环里故意堵 50 ms 看看看门狗是否复位。

## 例子：给 PID 与 CRC 写测试

位置式 PID（`out = Kp·e + Ki·Σe·dt`，输出限幅），先在主机上定数字、再写断言：

| 用例 | 参数 | 预期 |
| --- | --- | --- |
| 纯比例 | Kp=2, Ki=0, 误差 e=5 | 输出 10 |
| 限幅 | 上例输出上限 8 | 输出 8，不是 10 |
| 积分 | Kp=0, Ki=0.5, dt=0.1 s, e=10，连续 10 步 | 每步积分增加 10×0.5×0.1 = 0.5，第 10 步输出 5.0 |
| 抗饱和 | 输出已到上限，e 仍为正，连续 100 步后 e 变负 | 输出应立刻下降，而不是积分累积到很大后过冲 |
| CRC | `"123456789"` 的 CRC-16/MODBUS | 0x4B37 |

「抗饱和」那一条在板上最难复现（要让电机堵转一段时间），在主机上改一个参数就能跑。**这就是主机测试的价值**：把需要现场复现的边界条件变成可重复的断言。

## 深化：固件测试金字塔

| 层 | 内容 | 数量 | 单次耗时 | 抓什么 |
| --- | --- | --- | --- | --- |
| 底：主机单元测试 | 纯逻辑，假 HAL | 几百个 | 毫秒级，全部几秒 | 算法、边界、状态机 |
| 中：模拟器集成测试 | QEMU / Renode 跑整个固件 | 几十个 | 秒级 | 启动、协议栈、任务交互 |
| 顶：HIL 冒烟测试 | 真板加测试台 | 十几个 | 分钟级 | 时序、电源、真实外设、掉电 |

越往上越接近真实、越慢越贵、越难复现失败。原则：**能在下层抓到的 bug，不要放到上层**；HIL 只留「必须真硬件才能发现」的项，例如掉电恢复、总线时序、模拟量标定，并把每个失败都沉淀成下层的一条回归用例。

## 常见坑

1. 业务逻辑里直接调 HAL 和读寄存器，导致主机上根本编不过，测试写不出来。
2. 在主机上用 `int` 做测试，目标板上是 16 位或 32 位，行为不同；关键运算用 `uint16_t` / `int32_t` 这类定宽类型。
3. 测试里依赖真实时间（`sleep`），测试慢且偶发失败；应注入 `now_ms()`。
4. 只追求覆盖率数字，断言写得很弱（只调用不检查结果）。
5. HIL 测试没有设超时与复位，一次卡死整个 CI 队列。
6. 模拟器通过就认为板上没问题，时序和电源问题完全测不到。

## 自测题

> [!QUESTION] 怎样让「读 ADC 然后判断超温」的逻辑能在 PC 上测试？
> 把 ADC 读取抽象成函数指针（HAL 接口），业务逻辑只通过接口取数据；测试时传入返回预设值的假函数，板上传入真驱动，业务代码同一份。

> [!QUESTION] CRC-16/MODBUS 对 ASCII 串 "123456789" 的结果应是多少，为什么适合作测试用例？
> 结果是 0x4B37。它是 CRC 算法通用的标准校验串，结果公开，可一次验证多项式、初值、反射方式是否都正确。

> [!QUESTION] QEMU 与 HIL 各自能发现什么？为什么不能互相替代？
> QEMU 适合启动、协议栈和纯 CPU 逻辑，外设与时序不精确；HIL 能发现真实时序、电源、模拟量与掉电问题，但慢且贵。所以大部分用例放模拟器与主机，少量关键项放 HIL。

> [!QUESTION] CI 里怎样判定一次测试失败？
> 测试程序在有失败断言时返回非零退出码，或脚本比对串口输出不符就抛异常；CI 以退出码非零判失败。所以自制框架的 `main` 要 `return g_fail != 0`。

> [!QUESTION] 为什么说「抗饱和」类用例适合在主机测试而不是在板上？
> 它需要长时间输出饱和再反向才能暴露，板上要让电机堵转几十秒，不安全且难重复；主机上只需设置参数，几毫秒跑完并可进回归。
