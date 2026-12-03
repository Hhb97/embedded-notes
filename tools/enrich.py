#!/usr/bin/env python3
"""给每页插入一节页专属的「例子」：可照着做的代码、数值或测量步骤。

用法：python tools/enrich.py；已存在「## 例子」的页面会跳过。
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

EXTRA = {
    # ==================== 从这里开始 ====================
    'start/roadmap': ('例子：七天上手计划', '''不要按章节平均分配时间，按「能跑出什么」推进：

```text
第 1 天：51 最小系统接线，点灯成功
第 2 天：按键控制 LED，理解上拉与消抖
第 3 天：定时器产生 1 ms tick，LED 每秒翻转
第 4 天：串口收发一个字节，PC 端看到字符
第 5 天：换 STM32 板，点灯 + 串口打印
第 6 天：用逻辑分析仪看一次 I2C 波形
第 7 天：把前 6 天的代码整理成一个 Git 仓库
```

每一天的验收标准都是**能看到一个具体结果**，而不是「看完了某一章」。'''),

    'start/c-hardware': ('例子：用位操作改寄存器', '''假设 P1 接了 4 个 LED，当前值是 `0xA5`，要把第 2 位置 1、第 3 位清 0，其他位不变：

```c
unsigned char p1 = 0xA5;          // 1010 0101
p1 |=  (1 << 2);                  // 1010 0101 → 1010 0101（本来就是 1）
p1 &= ~(1 << 3);                  // 1010 0101 → 1001 0101
```

再看一个中断共享变量的例子：

```c
volatile unsigned char rx_done = 0;   // 中断里置 1，主循环里查询
void uart_isr(void) interrupt 4 { rx_done = 1; }
```

去掉 `volatile` 后，编译器可能把主循环里的 `while(!rx_done);` 优化成死循环——因为它认为这个变量没人改。'''),

    # ==================== 51 ====================
    'c51/min-system': ('例子：晶振不起振怎么量', '''现象：程序烧录成功，LED 不闪，串口无输出。

```text
1. 万用表量 VCC：应为 5 V（或芯片要求值）
2. 示波器看 XTAL1：应有约 11.0592 MHz 波形，幅值接近 VCC 的一半以上
3. 看 RST：上电瞬间为高，约 100 ms 后回到低
4. 量 EA：应为高电平
```

若 XTAL 无波形，先查两颗 20 pF 负载电容是否焊反或虚焊；若波形幅度很小，可能是晶振负载电容不匹配。先排除硬件，再怀疑代码。'''),

    'c51/gpio': ('例子：按键按一次 LED 翻转一次', '''```c
#include <reg52.h>
sbit LED = P1^0;
sbit KEY = P1^4;              // 按键接 P1.4，按下为低

void delay_ms(unsigned int n) {
    unsigned int i;
    while (n--) for (i = 0; i < 110; i++);
}

void main(void) {
    P1 = 0xFF;                // 准双向 IO：先写 1 才能读输入
    while (1) {
        if (KEY == 0) {
            delay_ms(20);     // 抖动等待
            if (KEY == 0) {   // 二次确认
                LED = ~LED;
                while (KEY == 0);   // 等松开，避免连触发
            }
        }
    }
}
```

这个版本简单但会阻塞。把它改成定时扫描版，就是 [裸机架构与状态机](#/rtos/baremetal) 的练习。'''),

    'c51/timer-irq': ('例子：用定时器做 1 ms 心跳', '''12 MHz 经典 12T 内核，机器周期 1 μs，定时 1 ms 需要 1000 次计数：

```c
unsigned int tick_ms;

void timer0_init(void) {
    TMOD |= 0x01;             // T0 模式 1：16 位定时
    TH0 = (65536 - 1000) / 256;
    TL0 = (65536 - 1000) % 256;
    ET0 = 1; EA = 1; TR0 = 1;
}

void t0_isr(void) interrupt 1 {
    TH0 = (65536 - 1000) / 256;   // 模式 1 必须重装
    TL0 = (65536 - 1000) % 256;
    tick_ms++;
}

void main(void) { timer0_init(); while (1); }
```

在主循环用 `if (tick_ms - last >= 500) { LED = ~LED; last = tick_ms; }` 就能得到 1 Hz 闪烁，且主循环不再被延时阻塞。'''),

    'c51/uart': ('例子：11.0592 MHz 下的 9600 波特率', '''经典 51 用定时器 1 模式 2 作波特率发生器，晶振 11.0592 MHz、SMOD=0 时：

```text
机器周期 = 12 / 11.0592 MHz ≈ 1.085 μs
9600 波特率对应初值 ≈ 253（0xFD）
```

```c
TMOD |= 0x20;                 // T1 模式 2：8 位自动重装
TH1 = TL1 = 0xFD;
SCON = 0x50;                  // 模式 1，允许接收
TR1 = 1;

void main(void) {
    while (1) {
        if (RI) { RI = 0; SBUF = SBUF + 1; }   // 收到字符 +1 回发
        if (TI) TI = 0;
    }
}
```

在串口助手发 `A`，应收到 `B`；若收到乱码，先查双方波特率与晶振。'''),

    'c51/display-bus': ('例子：数码管显示 1234', '''共阴极、位选低有效，四位数码管逐位扫描：

```c
code unsigned char seg[] = {0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07,0x7F,0x6F};
unsigned char digits[4] = {1,2,3,4};

void scan(void) {
    unsigned char i;
    for (i = 0; i < 4; i++) {
        P2 = 0xFF;             // 先关位选，避免鬼影
        P0 = seg[digits[i]];   // 段码
        P2 = ~(1 << i);        // 选中第 i 位
        delay_ms(2);
    }
}
```

每轮约 8 ms，整屏刷新率约 125 Hz，肉眼不会闪。若看到某位特别亮或暗，查该位的位选驱动能力。'''),

    # ==================== 电路与实例 ====================
    'circuit/basics': ('例子：把 LED 换成蜂鸣器', '''5 V 有源蜂鸣器需要约 20 mA，直接用 IO 驱动不可靠。用 NPN 三极管低边驱动：

```text
基极电阻 R = (5 - 0.7) / 0.004 mA ≈ 1 kΩ
按 hFE = 50 估算：Ic ≈ 4 mA × 50 = 200 mA，足够
```

接法：IO → 1 kΩ → 基极；集电极接蜂鸣器负极，蜂鸣器正极接 5 V；发射极接地。

验证：万用表量基极约 0.7 V，蜂鸣器两端约 5 V；IO 输出低时三极管截止，蜂鸣器不响。'''),

    'circuit/led-button': ('例子：3.3 V 场景怎么改参数', '''如果 MCU 是 3.3 V，LED 蓝灯压降约 3.0 V，目标 2 mA：

```text
R = (3.3 - 3.0) / 0.002 = 150 Ω
P = I²R = 0.000004 × 150 = 0.6 mW
```

按键上拉改为 3.3 V 时，10 kΩ 的低电平电流为 `3.3/10k = 0.33 mA`，仍可忽略。

注意：蓝/白 LED 的压降高于红灯，照搬红色的 330 Ω 会明显偏暗。'''),

    'circuit/min-system-51': ('例子：用示波器验证复位时序', '''通道 1 接 RST，通道 2 接 XTAL1，触发条件设为 RST 上升沿：

```text
预期现象：
- RST 上电后保持高约 100 ms，然后缓慢降到低
- XTAL1 在复位结束前已经开始振荡
```

若 RST 还没回到低电平程序就开始跑，或晶振比复位晚稳定，就是复位参数不合适。把 C4 从 10 μF 换成 22 μF 再测一次，通常能解决「冷启动偶尔失败」。'''),

    'circuit/stm32-min': ('例子：用串口下载程序', '''按 BOOT0 键并保持，再按复位键松开，芯片进入系统 bootloader：

```text
1. BOOT0 = 1，BOOT1 = 0
2. 复位 → 从系统存储器启动
3. 串口工具发送握手字节 0x7F，应收到 0x79（ACK）
4. 下载完成后把 BOOT0 拉回 0，再复位
```

如果一直收不到 ACK，先查串口电平是否为 3.3 V TTL、TX/RX 是否交叉、BOOT0 是否真的为高。'''),

    'circuit/driver': ('例子：选一个驱动 12 V 继电器的 MOS', '''继电器线圈电流约 70 mA，电源 12 V，IO 为 3.3 V：

```text
电压余量：Vds ≥ 2 × 12 V = 24 V → 选 30 V 以上
电流余量：Id ≥ 2 × 70 mA = 140 mA → 选 500 mA 以上
导通电阻：Rds(on) 在 Vgs=3.3 V 时要足够小
逻辑电平：选标称 3.3 V 驱动的型号，不能用只在 10 V 下完全导通的管子
```

验证：导通时量 MOS 漏源电压，应接近 0 V；若接近 1 V 以上，说明没有完全导通，会发热。'''),

    'circuit/sensor-interface': ('例子：用 NTC 分压测温度', '''10 kΩ NTC 与 10 kΩ 固定电阻串联分压，接 3.3 V：

```text
Vout = 3.3 × 10k / (Rntc + 10k)
25 ℃ 时 Rntc = 10 kΩ → Vout = 1.65 V
```

12 位 ADC 读数约 `1.65 / 3.3 × 4095 ≈ 2048`。温度升高时 NTC 阻值下降，Vout 上升。用查表法把 ADC 值换成温度，比直接用 B 值公式在 MCU 上更省算力。'''),

    # ==================== STM32 ====================
    'stm32/clock': ('例子：验证 PLL 是否真的跑在 72 MHz', '''CubeMX 配置 HSE=8 MHz、PLL×9 后，把 MCO 引脚输出系统时钟：

```c
HAL_RCC_MCOConfig(RCC_MCO, RCC_MCO1SOURCE_SYSCLK, RCC_MCODIV_1);
```

用示波器或频率计测 PA8，应看到约 72 MHz。若只有 8 MHz，说明仍在使用 HSE 或 HSI，PLL 切换失败。

再测一次 APB1 定时器时钟：PWM 频率算出来总是差一倍时，多半是没算 APB 倍频规则。'''),

    'stm32/gpio-hal': ('例子：按键中断控制 LED', '''```c
HAL_GPIO_Init(GPIOA, &gpio);   // PA0 输入，上拉
HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0);
HAL_NVIC_EnableIRQ(EXTI0_IRQn);

void HAL_GPIO_EXTI_Callback(uint16_t pin) {
    if (pin == GPIO_PIN_0) {
        HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
    }
}
```

若按下没反应，先量 PA0 电平：未按下应接近 3.3 V，按下接近 0 V。电平正确就查 EXTI 线映射与 NVIC 使能。'''),

    'stm32/nvic': ('例子：两个中断的优先级怎么排', '''假设按键 EXT0 与定时器 TIM2 都使用中断：

```c
HAL_NVIC_SetPriority(EXTI0_IRQn, 1, 0);  // 抢占 1
HAL_NVIC_SetPriority(TIM2_IRQn,   3, 0);  // 抢占 3
```

抢占数值越小优先级越高，所以按键可以打断定时器中断。反过来则不行。

如果希望两个中断同时挂起时按键先执行但不允许嵌套，就把两者抢占优先级设为相同、响应优先级设为不同。'''),

    'stm32/timer': ('例子：舵机 50 Hz 脉宽怎么算', '''舵机要求 20 ms 周期、0.5～2.5 ms 脉宽。定时器时钟 72 MHz：

```text
取 PSC = 72-1 → 计数时钟 1 MHz（1 μs 一次）
ARR = 20000-1 → 周期 20 ms（50 Hz）
0°   → CCR = 500  （0.5 ms）
90°  → CCR = 1500 （1.5 ms）
180° → CCR = 2500 （2.5 ms）
```

```c
__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_1, 1500);
```

若舵机抖动，先确认电源电流够不够，再量 PWM 频率是否为 50 Hz。'''),

    'stm32/usart-dma': ('例子：接收一帧 Modbus RTU', '''115200、8N1、变长帧，用 IDLE 判断帧尾：

```c
void USART1_IRQHandler(void) {
    if (__HAL_UART_GET_FLAG(&huart1, UART_FLAG_IDLE)) {
        __HAL_UART_CLEAR_IDLEFLAG(&huart1);
        HAL_UART_DMAStop(&huart1);
        uint32_t len = RX_SIZE - __HAL_DMA_GET_COUNTER(&hdma_usart1_rx);
        process_frame(rx_buf, len);
        HAL_UART_Receive_DMA(&huart1, rx_buf, RX_SIZE);
    }
}
```

验证：PC 连续发 8 字节，断点看 `len` 是否等于 8；若等于 0 或远大于 8，多半是 IDLE 标志没清或 DMA 没重启。'''),

    # ==================== 外设 ====================
    'periph/adc-dma': ('例子：把 ADC 码值换成电压', '''12 位 ADC、VREF=3.300 V，读到的码值为 2048：

```text
Vin = 2048 / 4095 × 3.300 ≈ 1.650 V
```

若 VREF 实际只有 3.200 V 而代码按 3.300 V 算，结果变成 1.650 V，真值其实是 `2048/4095×3.200 ≈ 1.600 V`，误差约 3%。

验证方法：输入一个已知的精密电压（如 1.000 V），比较 ADC 换算值与万用表读数；差值稳定说明是参考电压问题，抖动说明是采样时间或噪声问题。'''),

    'periph/i2c-spi': ('例子：读一块 EEPROM 的 ID 寄存器', '''软件模拟 I2C 或 HAL 均可，流程一致：

```text
1. 起始条件
2. 发地址 0xA0（写）→ 等 ACK
3. 发寄存器地址 0x00 → 等 ACK
4. 重复起始条件
5. 发地址 0xA1（读）→ 等 ACK
6. 读 1 字节 → 发 NACK → 停止
```

如果没有 ACK：先用逻辑分析仪看 SDA/SCL 是否有波形，再查地址是否是 7 位左移后的 8 位形式；总线一直为低则要按锁死恢复流程处理。'''),

    'periph/rtc-lp': ('例子：RTC 闹钟唤醒 Stop 模式', '''```c
HAL_RTC_SetAlarm_IT(&hrtc, &alarm, RTC_FORMAT_BIN);
HAL_SuspendTick();
HAL_PWR_EnterSTOPMode(PWR_LOWPOWERREGULATOR_ON, PWR_STOPENTRY_WFI);
SystemClock_Config();       // 唤醒后时钟要重新配置
HAL_ResumeTick();
```

验证：进入 Stop 前翻转 LED，唤醒后再翻转一次，用秒表计时。若闹钟没唤醒，先查 LSE 是否起振、闹钟中断是否使能。'''),

    'periph/storage': ('例子：设计一个参数槽位', '''每个槽位 64 字节：

```text
偏移 0~3   : magic 0xA5A5A5A5
偏移 4~7   : 序号（递增）
偏移 8~11  : 数据长度
偏移 12~59 : 参数结构体
偏移 60~63 : 前面所有字节的 CRC32
```

读取时遍历所有槽位，选 magic 正确、CRC 通过且序号最大的一个。写入时选序号最小的槽位擦除后写。

验证：写到一半断电再上电，参数应仍为上一份完整值。'''),

    # ==================== 系统与工程 ====================
    'rtos/baremetal': ('例子：把 delay 改成非阻塞', '''阻塞版：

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

用逻辑分析仪量两个任务的周期，应该分别稳定在 20 ms 和 30 ms 附近，而不是互相累加。'''),

    'rtos/freertos': ('例子：传感器任务通过队列发数据', '''```c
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
            printf("value=%u\\r\\n", v);
        }
    }
}
```

队列深度 8 足够吸收短时突发；若持续丢数据，说明上报任务处理太慢，应提高优先级或降低采样率。'''),

    'tools/ide': ('例子：从零编译一个 STM32 工程', '''用 PlatformIO 的最小流程：

```bash
pio project init --board bluepill_f103c8
# 把 main.c 放进 src/
pio run                 # 编译，生成 .pio/build/.../firmware.elf
pio run -t upload       # 通过 ST-Link 烧录
pio device monitor      # 打开串口监视器
```

`pio run` 报错先看芯片型号和框架是否匹配；烧录失败先看 ST-Link 是否被识别、SWD 引脚是否被占用。'''),

    'tools/debug': ('例子：定位一次 HardFault', '''在启动文件里找到 `HardFault_Handler`，改成：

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

拿到 PC 后，在 `.map` 文件里找到对应函数与地址区间。若 PC 落在 `malloc` 或 memcpy 附近，优先怀疑栈溢出与数组越界。'''),

    'tools/build': ('例子：把 commit hash 编进固件', '''Makefile 里生成头文件：

```make
HASH := $(shell git rev-parse --short HEAD)
echo '#define FW_HASH "$(HASH)"' > build/version.h
```

固件启动时通过串口打印 `FW_HASH`，现场返修时读出这个字符串，就能确定设备运行的是哪次提交。比 `v1.2_final_2.hex` 这类文件名可靠得多。'''),

    'tools/bootloader': ('例子：跳转到 App 前检查向量表', '''```c
uint32_t app_addr = 0x08004000;
if (((*(volatile uint32_t *)app_addr) & 0x2FFE0000) == 0x20000000) {
    __disable_irq();
    SCB->VTOR = app_addr;
    __set_MSP(*(volatile uint32_t *)app_addr);
    ((void (*)(void))(*(volatile uint32_t *)(app_addr + 4)))();
}
```

那个判断是在检查 App 的初始栈指针是否落在 RAM 范围内。若不检查就跳，App 区为空时会直接 HardFault，且很难定位。'''),

    # ==================== 项目 ====================
    'project/sensor-node': ('例子：定义一帧上报数据', '''```text
帧头  AA 55
序号  00 01
温度  2 字节（放大 100 倍，小端）
湿度  2 字节（放大 100 倍，小端）
状态  1 位：bit0=stale，bit1=低电量
CRC   2 字节
帧尾  0D 0A
```

25.6 ℃ 编码为 2560 = `0x0A00`，小端发送 `00 0A`。接收端先校验帧头与 CRC，再用序号判断是否是重复帧。'''),

    'project/oled-menu': ('例子：菜单状态机的一次转移', '''当前状态 `MENU_MAIN`，光标在「设置」上，收到 `KEY_ENTER`：

```c
case MENU_MAIN:
    if (ev == EV_ENTER && cursor == 1) {
        stack_push(MENU_MAIN);
        state = MENU_SETTING;
        cursor = 0;
        dirty = 1;
    }
    break;
case MENU_SETTING:
    if (ev == EV_BACK) {
        state = stack_pop();
        dirty = 1;
    }
    break;
```

`dirty=1` 触发局部重绘。如果按下后界面没变化，先用串口打印 `state` 和 `ev`，确认状态机是否收到事件。'''),

    'project/motor-pid': ('例子：一次 PID 计算', '''目标 1000 脉冲/秒，实测 940，采样周期 10 ms：

```text
err  = 60
P    = 0.8 × 60 = 48
积分 = 上次 200 + 60 = 260（上限 500）
I    = 0.02 × 260 = 5.2
微分 = (60 - 55) / 0.01 = 500 → D = 0.001 × 500 = 0.5
out  = 48 + 5.2 + 0.5 = 53.7
```

PWM 占空比在原基础上加 53.7（限幅到 ±100）。连续几次后若误差仍为正，积分项继续累积，直到稳态误差消失。'''),

    # ==================== 深入 ====================
    'advanced/memory': ('例子：从 map 文件看栈空间', '''在 `.map` 中搜索 `STACK` 或 `__initial_sp`：

```text
0x20005000  __initial_sp
0x20002000  __heap_base
```

若 RAM 起始是 `0x20000000`，则说明栈从 0x20005000 向下增长，堆从 0x20002000 向上增长，中间约 12 KB 可用。

验证栈高水位：启动前把栈区填 `0xA5`，运行复杂场景后检查还有多少连续 `0xA5`，剩余部分就是从未用到的栈空间。'''),

    'advanced/reliability': ('例子：用 GPIO 打点测最坏响应', '''在任务入口和出口各翻转一次 GPIO：

```c
task_entry: HAL_GPIO_WritePin(GPIOA, PIN, GPIO_PIN_SET);
            ... 任务主体 ...
            HAL_GPIO_WritePin(GPIOA, PIN, GPIO_PIN_RESET);
```

逻辑分析仪采集 10 秒，统计高电平宽度的最大值与 p99。若最大值远大于平均值，说明存在偶发阻塞。

常见的阻塞源：高优先级任务里有长临界区、`printf`、Flash 写入等待，以及低速总线超时。'''),
}


def main():
    done = 0
    for key, (title, body) in EXTRA.items():
        path = ROOT / 'docs' / (key + '.md')
        if not path.exists():
            print('SKIP missing', key)
            continue
        text = path.read_text(encoding='utf-8').replace('\r\n', '\n')
        if '## 例子' in text:
            continue
        marker = '## 深化：'
        if marker not in text:
            print('WARN no marker', key)
            continue
        section = '## ' + title + '\n\n' + body.strip() + '\n\n'
        text = text.replace(marker, section + marker, 1)
        path.write_text(text, encoding='utf-8')
        done += 1
    print('enriched:', done, 'of', len(EXTRA))


if __name__ == '__main__':
    main()
