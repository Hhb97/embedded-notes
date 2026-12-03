---
level: 深入
tags: [低功耗, 电流预算, Stop, Standby, tickless, 测量]
summary: 从占空比平均电流和电池寿命算起，讲清 STM32 的 Sleep/Stop/Standby、时钟与 GPIO 处理、唤醒代价、FreeRTOS tickless，以及怎样测微安级电流和找板级漏电。
---

# 低功耗设计：从电流预算到睡眠策略

> [!ABSTRACT] 一句话版本
> - 电池寿命 = 可用容量 ÷ **平均**电流；平均电流由占空比决定，先算预算再谈优化。
> - 进 Stop / Standby 只是第一步：悬空引脚、LDO 静态电流、电阻分压、没有使能脚的传感器，常常比 MCU 睡眠电流还大。
> - 微安级电流别用万用表估：用分流电阻 + 示波器或专用分析仪，看**波形**，别只看平均值。

## 一、先做电流预算

低功耗设备的电流在时间上是「窄脉冲 + 长平坦」。一个周期 T 内：

```text
I_avg = ( I_active × t_active + I_sleep × t_sleep ) / T
寿命  = 可用容量(mAh) ÷ ( I_avg + 自放电等效电流 )
```

<figure class="fig">
<svg viewBox="0 0 760 250" class="dg" role="img" aria-label="图 1：电流随时间变化，短暂的活动脉冲加上长时间的睡眠平台，平均电流介于两者之间">
<line class="l" x1="60" y1="30" x2="60" y2="205" marker-end="url(#arr)"/>
<line class="l" x1="60" y1="205" x2="745" y2="205" marker-end="url(#arr)"/>
<text class="ts" x="40" y="24" text-anchor="middle">电流</text>
<text class="ts" x="728" y="224" text-anchor="middle">时间</text>
<rect class="b3" x="110" y="75" width="26" height="130" rx="2"/>
<rect class="b3" x="410" y="75" width="26" height="130" rx="2"/>
<line class="ld" x1="60" y1="198" x2="745" y2="198"/>
<text class="ta" x="620" y="184" text-anchor="middle">I_avg ≈ 33 µA（高度非等比例）</text>
<text class="tb" x="123" y="62" text-anchor="middle">活动 40 ms</text>
<text class="ts" x="123" y="48" text-anchor="middle">6.5 mA</text>
<text class="ts" x="270" y="140" text-anchor="middle">Stop 睡眠 9.96 s</text>
<text class="ts" x="270" y="158" text-anchor="middle">约 7 µA（贴着横轴）</text>
<line class="l" x1="123" y1="232" x2="423" y2="232" marker-end="url(#arr)"/>
<line class="l" x1="423" y1="232" x2="123" y2="232" marker-end="url(#arr)"/>
<text class="ts" x="273" y="244" text-anchor="middle">周期 T = 10 s</text>
<rect class="bg" x="470" y="70" width="270" height="76" rx="8"/>
<text class="ts" x="605" y="90" text-anchor="middle">活动占 0.4 % 的时间</text>
<text class="ts" x="605" y="110" text-anchor="middle">却贡献约 79 % 的电荷</text>
<text class="ts" x="605" y="130" text-anchor="middle">优化要先找「面积」最大的那块</text>
</svg>
<figcaption>图 1：电流剖面。看平均电流要看「脉冲面积」，不是看脉冲有多高或睡眠有多低</figcaption>
</figure>

**例子预算**：每 10 s 醒来一次，STM32 + 传感器活动 40 ms、共 6.5 mA；睡眠合计 7 µA（MCU Stop + RTC 3.5、传感器 0.5、LDO 静态电流 2、其他漏电 1，单位 µA）。

- 活动电荷：6.5 mA × 0.04 s = 0.26 mA·s
- 睡眠电荷：0.007 mA × 9.96 s = 0.0697 mA·s
- I_avg = (0.26 + 0.0697) / 10 = 0.033 mA = **33 µA**

天真的寿命：1000 mAh ÷ 0.033 mA ≈ 30 300 h ≈ 3.5 年。再算现实因素：锂电池自放电按每月 2%～3% 估（以电池手册为准），取 2.5 % × 1000 mAh = 25 mAh / 720 h ≈ **35 µA**，和负载一样大；放电到截止电压前只有约 80 % 容量可用：

```text
可用 800 mAh ÷ (33 + 35) µA ≈ 11 800 h ≈ 490 天 ≈ 1.3 年
```

结论：自放电和 LDO 静态电流让寿命缩水超过一半。若误用静态电流约 5 mA 级的老式 LDO（以手册为准），仅它就让 800 mAh 撑不过一周。2 节 AA 碱性电池的标称容量约 2000～2800 mAh（强烈依赖放电电流，以手册为准），电压会从 3.0 V 一路掉到 1.8 V 附近，要确认 MCU 与传感器的最低工作电压，以及稳压方案在低压时是否还在调节。

## 二、STM32 的低功耗模式

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：功耗模式层级：Run、Sleep、Stop、Standby，越往下电流越低、保留内容越少、唤醒越慢">
<text class="tb" x="110" y="22" text-anchor="middle">模式</text>
<text class="tb" x="260" y="22" text-anchor="middle">电流量级</text>
<text class="tb" x="440" y="22" text-anchor="middle">保留内容</text>
<text class="tb" x="640" y="22" text-anchor="middle">唤醒源与代价</text>
<rect class="b4" x="20" y="38" width="120" height="48" rx="8"/>
<rect class="b3" x="20" y="98" width="120" height="48" rx="8"/>
<rect class="b2" x="20" y="158" width="120" height="48" rx="8"/>
<rect class="b5" x="20" y="218" width="120" height="48" rx="8"/>
<rect class="b" x="150" y="38" width="590" height="48" rx="8"/>
<rect class="b" x="150" y="98" width="590" height="48" rx="8"/>
<rect class="b" x="150" y="158" width="590" height="48" rx="8"/>
<rect class="b" x="150" y="218" width="590" height="48" rx="8"/>
<text class="tb" x="80" y="62" text-anchor="middle" dominant-baseline="middle">Run</text>
<text class="tb" x="80" y="122" text-anchor="middle" dominant-baseline="middle">Sleep</text>
<text class="tb" x="80" y="182" text-anchor="middle" dominant-baseline="middle">Stop</text>
<text class="tb" x="80" y="242" text-anchor="middle" dominant-baseline="middle">Standby</text>
<text class="ts" x="260" y="62" text-anchor="middle" dominant-baseline="middle">mA～数十 mA（随频率）</text>
<text class="ts" x="260" y="122" text-anchor="middle" dominant-baseline="middle">约 mA 级，CPU 时钟停</text>
<text class="ts" x="260" y="182" text-anchor="middle" dominant-baseline="middle">约几 µA～几十 µA</text>
<text class="ts" x="260" y="242" text-anchor="middle" dominant-baseline="middle">约亚 µA～几 µA</text>
<text class="ts" x="440" y="62" text-anchor="middle" dominant-baseline="middle">全部</text>
<text class="ts" x="440" y="122" text-anchor="middle" dominant-baseline="middle">全部 RAM、寄存器、外设</text>
<text class="ts" x="440" y="182" text-anchor="middle" dominant-baseline="middle">RAM 与寄存器，主时钟全停</text>
<text class="ts" x="440" y="242" text-anchor="middle" dominant-baseline="middle">仅备份域 / RTC 等</text>
<text class="ts" x="640" y="62" text-anchor="middle" dominant-baseline="middle">—</text>
<text class="ts" x="640" y="122" text-anchor="middle" dominant-baseline="middle">任意中断，几个周期</text>
<text class="ts" x="640" y="182" text-anchor="middle" dominant-baseline="middle">EXTI / RTC，数 µs～数十 µs</text>
<text class="ts" x="640" y="242" text-anchor="middle" dominant-baseline="middle">WKUP / RTC，等同复位，ms 级</text>
</svg>
<figcaption>图 2：模式层级（数量级示意，具体数值以所用器件手册为准）。越往下越省，但保留越少、唤醒越慢</figcaption>
</figure>

要点（寄存器级细节因系列而异，以参考手册为准）：

- **Sleep**：执行 `WFI` / `WFE`，CPU 停但外设继续，任意中断唤醒，续跑下一条指令。`HAL_PWR_EnterSLEEPMode(PWR_MAINREGULATOR_ON, PWR_SLEEPENTRY_WFI)`。
- **Stop**：1.2 V 域时钟全停，RAM 与寄存器保持，唤醒后从断点继续；唤醒后系统时钟回到默认内部 RC，要重配 `SystemClock_Config()`。
- **Standby**：核心域断电，唤醒等于一次复位，只有备份域（RTC、备份寄存器）和少数唤醒逻辑保持；用 `__HAL_PWR_GET_FLAG(PWR_FLAG_SB)` 区分「上电复位」与「Standby 唤醒」。部分 L 系列还有 Stop 2、Shutdown 等更细的模式，以手册为准。

```c
/* Stop 模式 + RTC 唤醒（F1/F4 风格 HAL 调用，其他系列宏名略有差异） */
HAL_SuspendTick();                                   // 否则 SysTick 一毫秒就把你唤醒
HAL_PWR_EnterSTOPMode(PWR_LOWPOWERREGULATOR_ON, PWR_STOPENTRY_WFI);
SystemClock_Config();                                // 唤醒后恢复 PLL / 时钟树
HAL_ResumeTick();

/* Standby：唤醒后从复位向量重新开始 */
if (__HAL_PWR_GET_FLAG(PWR_FLAG_SB)) {               // main() 开头判断
    __HAL_PWR_CLEAR_FLAG(PWR_FLAG_SB);               // 是从 Standby 醒来的，读备份寄存器恢复现场
}
HAL_PWR_EnableWakeUpPin(PWR_WAKEUP_PIN1);            // 先使能唤醒源，再进入
HAL_PWR_EnterSTANDBYMode();
```

RTC 与唤醒原因的保存见 [RTC、看门狗与低功耗](#/periph/rtc-lp)。

## 三、降频与时钟门控

CMOS 动态功耗约为 P ≈ C·V²·f：频率减半，动态电流大致减半，但**完成同一任务的时间翻倍**。所以降频不一定省能量，要和「跑完立刻睡」比较（race to idle）。设某任务需 100 万个周期（电流为**假设值**，仅示意）：

| 方案 | 耗时 | 电流 | 电荷 |
| --- | --- | --- | --- |
| 8 MHz 运行 | 125 ms | 3 mA | 0.375 mA·s |
| 48 MHz 运行（有固定静态部分，电流不线性增长） | 20.8 ms | 12 mA | 0.25 mA·s |

只要睡眠电流足够小，**快跑快睡**往往更省；但有 Flash 等待周期、电压档、PLL 起振时间要计入，务必实测。外设时钟用完即关：`__HAL_RCC_SPI1_CLK_DISABLE()`；定时器、ADC、DMA 同理；进 Stop 前确认没有 DMA 传输或串口发送未完成，否则会被截断。

## 四、GPIO 与外设在睡眠中的状态

- **悬空输入会漏电**：输入电压停在中间电平时，施密特输入级的上下管同时半导通，持续耗电，还会因噪声翻转反复触发。未用引脚配成**模拟输入**（`GPIO_MODE_ANALOG`，输入缓冲关闭，漏电最小）或有明确的上下拉。
- **输出与外部电阻**：脚上拉 10 kΩ 到 3.3 V，若睡眠时被拉低，就有 3.3 V / 10 kΩ = 330 µA；换 100 kΩ 变 33 µA，睡眠前把该脚设成输入或让它与上拉同电平。I2C 上拉同理。
- **反向供电**：MCU 睡眠、外设仍有电时，高电平信号可能经保护二极管倒灌，让断电域「半死不活」地耗电。
- **调试口**：SWD 接着时，部分系列的调试模块会让电流偏大；用独立供电、拔掉调试器实测。

```c
GPIO_InitTypeDef g = {0};
g.Pin  = GPIO_PIN_All & ~(GPIO_PIN_13 | GPIO_PIN_14);   // 保留 SWD 脚方便下载
g.Mode = GPIO_MODE_ANALOG;  g.Pull = GPIO_NOPULL;
HAL_GPIO_Init(GPIOB, &g);                               // 未用端口整体设为模拟输入
```

## 五、唤醒延迟与能量盈亏

唤醒本身要花时间和电荷（时钟起振、稳压器稳定、PLL 锁定、重新初始化）。**休眠值不值得，看空闲时间能否摊平唤醒代价**：

```text
盈亏点 t = 唤醒额外电荷 Q_tr ÷ ( I_浅睡 − I_深睡 )
```

例：Sleep 1.5 mA，Stop 10 µA，Stop 唤醒耗 0.2 ms @ 5 mA，则 Q_tr = 5 mA × 0.2 ms = 1 µC，t = 1 µC / (1.5 − 0.01) mA ≈ 0.67 ms。空闲超过约 1 ms 就该进 Stop，更短就停在 Sleep（以上为假设数字，用你的实测值替换）。延迟要求同样关键：Standby 唤醒后相当于重启，需要 ms 级才能响应；做按键即时响应的设备用 Stop，做小时级上报的设备用 Standby。

**FreeRTOS tickless idle**：默认每 1 ms 的 tick 中断会把休眠打断。在 `FreeRTOSConfig.h` 里设 `configUSE_TICKLESS_IDLE 1`，空闲任务发现下一次要运行的时间足够长（`configEXPECTED_IDLE_TIME_BEFORE_SLEEP`），就停掉 tick 睡过去，醒来后补齐 tick 计数。常用钩子是 `configPRE_SLEEP_PROCESSING(x)` / `configPOST_SLEEP_PROCESSING(x)`，在里面关外设时钟、做模式选择；也可以自己实现 `portSUPPRESS_TICKS_AND_SLEEP`。注意：用 HAL 时 HAL 自己的 1 ms tick 也要换到别的定时器（如 TIM6），否则仍会打断。任务与调度见 [FreeRTOS：任务、同步与优先级反转](#/rtos/freertos)。

## 六、怎样测微安级电流

| 方法 | 能看到什么 | 局限 |
| --- | --- | --- |
| 万用表串联 | 稳态平均值 | 负载电压降（burden）可能让 MCU 欠压；刷新慢、自动换挡瞬间开路；看不到 40 ms 脉冲 |
| 分流电阻 + 示波器 | 完整电流波形、脉冲宽度 | 小电流时压降太小，需差分探头或放大 |
| 专用分析仪（如 Nordic PPK2、Joulescope 一类） | 纳安到安培宽量程、自动积分 | 价格；仍要注意测量点与接地 |

分流电阻例：串联 10 Ω，活动时 6.5 mA 产生 65 mV（示波器 10 mV/div 可见），但睡眠 7 µA 只产生 70 µV，淹没在噪声里。做法：**两挡分流**（睡眠用 1 kΩ，7 µA 产生 7 mV；活动用 10 Ω，用 MOSFET 或继电器切换），或先放大再采集。用示波器的积分/均值功能对一整个周期求电荷，再除以 T 得 I_avg，和预算对照。测量前断开调试器，并让被测板的所有外设（USB 串口芯片、LED）都处于最终产品状态。

## 七、板级漏电清单

| 漏电源 | 典型数字 | 处理 |
| --- | --- | --- |
| 电源指示 LED | 3.3 V、1 kΩ、红 LED ≈ 1.3 mA，比睡眠电流大两到三个数量级 | 量产不贴或用 MCU 控制 |
| 老式 LDO 静态电流 | 毫安级（以手册为准） | 换低 Iq LDO / DC-DC，看轻载效率 |
| 电池分压测电压 | 100 k + 100 k 接 4.2 V = 21 µA | 改 1 M + 1 M（约 2 µA）或用 MOSFET 开关分压，ADC 采样前给足稳定时间 |
| 没有使能脚的传感器 | 睡眠仍几十～几百 µA | 用 GPIO 或高边开关给传感器供电，采样后断开 |
| USB 转串口芯片 / 上拉 | 视器件而定 | 电池供电时断开其供电，或放在独立电源域 |
| 外部 Flash / 存储 | 待机电流以手册为准 | 用 deep power-down 命令 |

## 例子：给图 1 的节点复盘「该先优化哪里」

用第一节的数字做灵敏度分析（只改一项，其余不变）：

- 活动时间 40 ms → 20 ms：I_avg = (0.13 + 0.0697)/10 ≈ 20 µA，**降 40 %**；
- 睡眠电流 7 µA → 3.5 µA：I_avg = (0.26 + 0.0349)/10 ≈ 29.5 µA，只降 10 %；
- 若板上还有 100 k + 100 k 电池分压（多出 21 µA，睡眠变 28 µA，I_avg 约 54 µA），改成 1 M + 1 M 一次省回约 19 µA，I_avg 降约 35 %，比压缩活动时间更便宜。

流程：先实测得到真实波形，对照预算表找差异最大的一项，再改，再测。**没有测量就没有优化**。

## 深化：自放电与电池选型

当平均电流降到几十 µA，电池自放电会变成主要对手：锂亚电池（如 ER 系列）自放电每年约 1 % 量级，常用于十年寿命的表计；普通锂离子则每月几个百分点，并且还有保护板自耗电（以手册为准）。选电池先看「自放电 + 工作温度 + 脉冲电流能力」：电池内阻大时，活动脉冲会让电压骤降触发 MCU 欠压复位，需要并一个低 ESR 大电容（几十到几百 µF）吸收脉冲，同时留意电容漏电流也会计入睡眠电流。

> [!TIP] 先建预算表再动手
> 把每个器件的活动 / 睡眠电流、时间占比列成表，预期寿命算出来再对照实测；差距超过 20 % 就是还有漏电没找到。

## 常见坑

1. 带着调试器测睡眠电流，读数偏大还以为芯片坏了
2. 未用引脚悬空，或睡眠时仍驱动着带上拉的低电平
3. 进 Stop 前没关 SysTick，被 1 ms tick 反复唤醒
4. Stop 唤醒后没重配时钟，串口波特率全错
5. 用普通万用表测脉冲电流，平均值和实际相差几倍
6. 忽略 LDO 静态电流、电池分压电阻和自放电
7. 唤醒太频繁，唤醒代价超过睡眠节省

## 自测题

> [!QUESTION] 某节点每 10 s 活动 40 ms@6.5 mA，睡眠 7 µA，平均电流是多少？
> I_avg = (6.5 mA × 0.04 s + 0.007 mA × 9.96 s) / 10 s = 0.33 mA·s / 10 s ≈ 33 µA。活动电荷占约 79 %，优化应先压缩活动时间和活动电流。

> [!QUESTION] 同样 1000 mAh 的锂电池，为什么算出来的寿命比 1000 ÷ I_avg 短得多？
> 要扣掉不可用容量（约 20 % 留给截止电压）和自放电（每月约 2.5 % 即约 35 µA 等效），例中 800 mAh ÷ 68 µA ≈ 490 天，不到天真结果 3.5 年的一半。

> [!QUESTION] Stop 与 Standby 的区别？分别适合什么场景？
> Stop 保留 RAM 和寄存器、唤醒后接着运行，唤醒数 µs 到数十 µs，适合需要快速响应的设备；Standby 核心域断电、唤醒等于复位、只有备份域保持，电流更低但唤醒到 ms 级，适合小时级上报。

> [!QUESTION] 为什么不能用万用表测 40 ms 脉冲的电流？应该怎么测？
> 万用表刷新慢、自动换挡会瞬间开路，串入的 burden 电压还可能让 MCU 欠压，只能得到不可靠的平均值。应串联分流电阻用示波器看波形并积分，或用专用分析仪，并分挡测睡眠与活动电流。

> [!QUESTION] 分压电阻 100 k + 100 k 监测 4.2 V 电池，睡眠时多耗多少电流？怎么改？
> 4.2 V / 200 kΩ = 21 µA，比 7 µA 的睡眠预算还大。改成 1 M + 1 M 约 2.1 µA，或用 MOSFET 在测量时才接通分压，并等待 ADC 输入稳定后采样。
