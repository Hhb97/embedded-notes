---
level: 基础
tags: [STM32, GPIO, HAL, LL, 推挽, 开漏]
summary: STM32 GPIO 的八种模式与 HAL 库封装：推挽、开漏、上拉下拉、复用功能，以及为什么 HAL 慢但好用。
---

# GPIO 与 HAL 库

> [!ABSTRACT] 一句话版本
> - GPIO 不只是高低电平：输入/输出、上拉/下拉、推挽/开漏、模拟与复用功能都要配置。
> - HAL 提供可移植的统一接口；LL 库更接近寄存器，代码更小、更快但依赖具体系列。
> - 引脚复用冲突（同一个引脚被两个外设占用）是极常见的硬件“灵异事件”。

## 一、八种模式怎么记

| 模式 | 典型用途 |
| --- | --- |
| 输入浮空 / 上拉 / 下拉 | 按键、外部数字信号 |
| 模拟输入 | ADC 采样 |
| 推挽输出 | LED、普通数字输出、SPI 时钟 |
| 开漏输出 | I2C、电平转换、线与 |
| 复用推挽 / 复用开漏 | 交给片上外设控制，如 UART、TIM、I2C |

> [!TIP] 一句话区分
> 普通模式由 CPU 写寄存器控制电平；复用模式由外设自动控制引脚。

<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：八种 GPIO 模式按输入输出分成两组">
<text class="th" x="380" y="30" text-anchor="middle">八种模式，其实是两组各四种</text>
<rect class="bg" x="36" y="50" width="340" height="200" rx="10"/>
<text class="tb" x="206" y="74" text-anchor="middle" dominant-baseline="middle">输入（四种）</text>
<rect class="b1" x="52" y="88" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="105" text-anchor="middle" dominant-baseline="middle">浮空输入 · 外部已有确定电平才能用</text>
<rect class="b2" x="52" y="128" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="145" text-anchor="middle" dominant-baseline="middle">上拉输入 · 按键接地式，最常用</text>
<rect class="b1" x="52" y="168" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="185" text-anchor="middle" dominant-baseline="middle">下拉输入 · 按键接 VCC 式</text>
<rect class="b3" x="52" y="208" width="308" height="34" rx="7"/>
<text class="ts" x="206" y="225" text-anchor="middle" dominant-baseline="middle">模拟输入 · ADC 专用，关掉数字输入</text>
<rect class="bg" x="384" y="50" width="340" height="200" rx="10"/>
<text class="tb" x="554" y="74" text-anchor="middle" dominant-baseline="middle">输出（四种）</text>
<rect class="b2" x="400" y="88" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="105" text-anchor="middle" dominant-baseline="middle">推挽输出 · 能拉能灌，驱动 LED</text>
<rect class="b4" x="400" y="128" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="145" text-anchor="middle" dominant-baseline="middle">开漏输出 · 只能灌，必须外部上拉</text>
<rect class="b5" x="400" y="168" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="185" text-anchor="middle" dominant-baseline="middle">复用推挽 · 交给外设，如 UART TX</text>
<rect class="b5" x="400" y="208" width="308" height="34" rx="7"/>
<text class="ts" x="554" y="225" text-anchor="middle" dominant-baseline="middle">复用开漏 · 交给外设，如 I2C</text>
<rect class="bg" x="40" y="262" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="280" text-anchor="middle" dominant-baseline="middle">两个问题就能定下来：方向是进还是出，控制权在 CPU 还是在外设</text>
<text class="ts" x="380" y="298" text-anchor="middle" dominant-baseline="middle">只要引脚接了片上外设（UART、I2C、SPI、PWM），就必须选「复用」那两种</text>
</svg>
<figcaption>图 2：八种模式不用死记。先问方向，再问归谁管，剩下的只是推挽还是开漏</figcaption>
</figure>

八种听起来多，其实问两个问题就定下来了：

1. **方向是进还是出？** 进就在左边四种里挑，出就在右边四种里挑。
2. **控制权归谁？** 归 CPU（你自己写 `HAL_GPIO_WritePin`）就用普通模式，归片上外设（UART、SPI、I2C、TIM）就必须用**复用**。

剩下的只是推挽还是开漏。**推挽能主动拉高也能拉低；开漏只能拉低，高电平靠外部上拉。**所以 I2C 这种「谁都能把线拉低」的总线只能用开漏，而普通输出用推挽。

最常见的配错有两个：

- **把 UART 的 TX 配成普通推挽输出**。引脚是能动，但归 CPU 管，UART 外设根本驱动不了它，现象是「串口一个字节都发不出来，示波器上 TX 一直是高」。
- **ADC 引脚没配成模拟输入**。数字输入缓冲没关掉，一方面会漏电影响采样精度，另一方面引脚电压在阈值附近时缓冲器反复翻转，徒增功耗。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：HAL 配置最终仍落到寄存器，理解这一层才能排查冲突">
<text class="ts" x="380" y="24" text-anchor="middle">HAL 是封装，不是魔法</text>
<rect class="b1" x="30" y="62" width="150" height="48" rx="9"/>
<rect class="b2" x="215" y="62" width="150" height="48" rx="9"/>
<rect class="b3" x="400" y="62" width="150" height="48" rx="9"/>
<rect class="b5" x="585" y="62" width="145" height="48" rx="9"/>
<line class="l" x1="180" y1="86" x2="215" y2="86" marker-end="url(#arr)"/>
<line class="l" x1="365" y1="86" x2="400" y2="86" marker-end="url(#arr)"/>
<line class="l" x1="550" y1="86" x2="585" y2="86" marker-end="url(#arr)"/>
<text class="ts" x="105" y="77" text-anchor="middle" dominant-baseline="middle">引脚模式</text>
<text class="ts" x="105" y="96" text-anchor="middle" dominant-baseline="middle">输入 / 输出 / 复用</text>
<text class="ts" x="290" y="77" text-anchor="middle" dominant-baseline="middle">HAL 初始化</text>
<text class="ts" x="290" y="96" text-anchor="middle" dominant-baseline="middle">Pin / Mode / Pull</text>
<text class="ts" x="475" y="77" text-anchor="middle" dominant-baseline="middle">寄存器配置</text>
<text class="ts" x="475" y="96" text-anchor="middle" dominant-baseline="middle">MODER / OTYPER 等</text>
<text class="ts" x="657" y="77" text-anchor="middle" dominant-baseline="middle">引脚电平</text>
<text class="ts" x="657" y="96" text-anchor="middle" dominant-baseline="middle">读写 / 外设控制</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">复用冲突 · 速度档位 · 开漏上拉，是三个高频坑</text>
</svg>
<figcaption>图 1：HAL 配置最终仍落到寄存器，理解这一层才能排查冲突</figcaption>
</figure>

## 二、HAL 与 LL 的分工

```c
GPIO_InitTypeDef gpio = {0};
gpio.Pin = GPIO_PIN_5;
gpio.Mode = GPIO_MODE_OUTPUT_PP;
gpio.Pull = GPIO_NOPULL;
gpio.Speed = GPIO_SPEED_FREQ_LOW;
HAL_GPIO_Init(GPIOA, &gpio);
HAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);
```

HAL 的好处是系列间接口接近、CubeMX 能直接生成初始化；代价是函数调用与状态检查带来额外开销。

LL 库提供更轻量的 `LL_GPIO_SetOutputPin()` 这类函数，适合时序敏感或代码体积紧张的场景。

## 三、速度与驱动能力

GPIO 速度档位控制的是输出驱动压摆率，不是“运行频率”。速度越高，边沿越陡、EMI 越大。

- 普通 LED、继电器控制用低速即可；
- SPI 时钟、PWM 输出按外设速率选档；
- 长线或未良好端接时，过高的压摆率会带来振铃，见 [实时性、EMC 与可靠性](#/advanced/reliability)。

## 四、复用冲突怎么排查

同一个物理引脚可能被 UART、TIM、SPI 等多个外设复用。排查顺序：

1. 查数据手册的引脚复用表；
2. 在 CubeMX 看是否有橙色冲突提示；
3. 用 `HAL_GPIO_DeInit()` 或重新分配引脚；
4. 确认没有两处代码重复初始化同一个引脚。

## 例子：按键中断控制 LED

```c
HAL_GPIO_Init(GPIOA, &gpio);   // PA0 输入，上拉
HAL_NVIC_SetPriority(EXTI0_IRQn, 2, 0);
HAL_NVIC_EnableIRQ(EXTI0_IRQn);

void HAL_GPIO_EXTI_Callback(uint16_t pin) {
    if (pin == GPIO_PIN_0) {
        HAL_GPIO_TogglePin(GPIOC, GPIO_PIN_13);
    }
}
```

若按下没反应，先量 PA0 电平：未按下应接近 3.3 V，按下接近 0 V。电平正确就查 EXTI 线映射与 NVIC 使能。

## 深化：开漏一定要有上拉

- I2C 用开漏是为了实现“线与”，总线上必须有上拉电阻。
- 开漏输出高电平实际靠上拉拉起，上升沿速度受电阻和总线电容影响。
- 未加上拉时，引脚永远读不到稳定的高电平。

> [!TIP] GPIO 速度不是运行频率
> 速度档位调的是边沿压摆率，不是 MCU 主频。

## 进阶：BSRR 与原子置位

`HAL_GPIO_WritePin()` 最终会操作 ODR，但读—改—写过程可能被中断打断。Cortex-M 提供 BSRR 寄存器，写 1 到低 16 位置位、写 1 到高 16 位清零，且是原子操作：

```c
GPIOA->BSRR = GPIO_PIN_5;             // 原子置位
GPIOA->BSRR = (uint32_t)GPIO_PIN_5 << 16;  // 原子清零
```

需要多个引脚同时变化时，一次写 BSRR 即可，避免引脚状态出现中间态（例如 SPI 片选与时钟先后变化）。

GPIO 锁定功能（LCKR）可防止配置被误改，适合安全相关引脚，但解锁序列繁琐，调试阶段一般不开。

## 常见坑

1. 复用引脚被两个外设同时占用
2. 开漏输出没加上拉
3. 输入模式没配上下拉导致悬空
4. 把 GPIO 速度设得越高越好
5. 反复初始化同一引脚

## 自测题

> [!QUESTION] 推挽与开漏的区别是什么？
> 推挽能主动输出高低电平；开漏只能主动拉低，高电平靠外部上拉，适合 I2C 和电平转换。

> [!QUESTION] HAL 与 LL 库各适合什么场景？
> HAL 接口统一、CubeMX 支持好，适合快速开发与跨系列移植；LL 更接近寄存器，适合时序敏感和体积受限场景。

> [!QUESTION] GPIO 速度档位影响什么？
> 影响输出压摆率与 EMI，不等于运行频率；长线过高的压摆率会产生振铃。

> [!QUESTION] 引脚复用冲突怎么排查？
> 查数据手册复用表、CubeMX 冲突提示，确认没有两处代码重复初始化同一引脚。
