---
level: 进阶
tags: [STM32, RTC, 看门狗, 低功耗, 唤醒]
summary: RTC、独立看门狗与低功耗模式：低速时钟从哪来，停机与待机模式的区别，以及唤醒后哪些状态会丢。
---

# RTC、看门狗与低功耗

> [!ABSTRACT] 一句话版本
> - RTC 与独立看门狗通常由 LSE/LSI 低速时钟驱动，主时钟停止后仍能工作。
> - STOP 模式保留 RAM 与寄存器，STANDBY 类似断电重启，只有备份域和 RTC 保持。
> - 低功耗设计的关键不是进入模式，而是**想清楚谁唤醒、唤醒后状态怎么恢复**。

## 一、低速时钟的选择

- **LSE**：外部 32.768 kHz 晶振，精度高，适合 RTC 走时；
- **LSI**：内部低速 RC，精度较低，但无需外部元件，适合看门狗。

RTC 用 LSI 时，_day_ 累计误差可能达到几分钟；做时间戳时必须用 LSE 或定期校时。

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：越省电，唤醒后需要恢复的状态越多">
<text class="ts" x="380" y="24" text-anchor="middle">低功耗不是“不开机”，而是“只留下必要状态”</text>
<rect class="b1" x="25" y="68" width="140" height="46" rx="9"/>
<rect class="b2" x="195" y="68" width="140" height="46" rx="9"/>
<rect class="b3" x="365" y="68" width="140" height="46" rx="9"/>
<rect class="b5" x="535" y="68" width="100" height="46" rx="9"/>
<rect class="b1" x="660" y="68" width="75" height="46" rx="9"/>
<line class="l" x1="165" y1="91" x2="195" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="335" y1="91" x2="365" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="505" y1="91" x2="535" y2="91" marker-end="url(#arr)"/>
<line class="l" x1="635" y1="91" x2="660" y2="91" marker-end="url(#arr)"/>
<text class="ts" x="95" y="82" text-anchor="middle" dominant-baseline="middle">Sleep</text>
<text class="ts" x="95" y="101" text-anchor="middle" dominant-baseline="middle">CPU 停 / 外设运行</text>
<text class="ts" x="265" y="82" text-anchor="middle" dominant-baseline="middle">Stop</text>
<text class="ts" x="265" y="101" text-anchor="middle" dominant-baseline="middle">RAM 保持</text>
<text class="ts" x="435" y="82" text-anchor="middle" dominant-baseline="middle">Standby</text>
<text class="ts" x="435" y="101" text-anchor="middle" dominant-baseline="middle">仅备份域保持</text>
<text class="ts" x="585" y="82" text-anchor="middle" dominant-baseline="middle">唤醒源</text>
<text class="ts" x="585" y="101" text-anchor="middle" dominant-baseline="middle">RTC / WKUP</text>
<text class="ts" x="697" y="82" text-anchor="middle" dominant-baseline="middle">恢复</text>
<text class="ts" x="697" y="101" text-anchor="middle" dominant-baseline="middle">重建状态</text>
<rect class="bg" x="20" y="178" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="190" text-anchor="middle" dominant-baseline="middle">LSE 走时准 · LSI 喂狗省事 · Standby 等价于复位</text>
</svg>
<figcaption>图 1：越省电，唤醒后需要恢复的状态越多</figcaption>
</figure>

## 二、看门狗不是复位按钮

独立看门狗（IWDG）由 LSI 驱动，一旦启动只能靠复位关闭。窗口看门狗（WWDG）要求在特定时间窗口内喂狗，能发现“跑得太快”或“卡在某处”。

> [!CAUTION] 别在主循环里无脑喂狗
> 卡死在某个任务里仍能喂狗时，看门狗失去意义。应在确认关键任务都完成后再喂，或由多个任务共同“签到”。

## 三、几种低功耗模式

| 模式 | 保持内容 | 唤醒源 | 典型电流 |
| --- | --- | --- | --- |
| Sleep | 全部 RAM/寄存器 | 任意中断 | 毫安级 |
| Stop | RAM/寄存器，时钟关闭 | 外部中断、RTC | 微安～几十微安 |
| Standby | 仅备份域/RTC | RTC 闹钟、WKUP 引脚 | 亚微安级 |

具体数值以芯片数据手册为准。

## 四、唤醒后要恢复什么

Stop 模式下通常从断点继续执行；Standby 唤醒相当于复位，程序从头执行。因此：

- 要把「上次为什么唤醒」写进备份寄存器；
- 外设时钟与 GPIO 要重新初始化；
- 对时间敏感的变量要用 RTC 时间戳重建，而不是假设连续性。

## 例子：RTC 闹钟唤醒 Stop 模式

```c
HAL_RTC_SetAlarm_IT(&hrtc, &alarm, RTC_FORMAT_BIN);
HAL_SuspendTick();
HAL_PWR_EnterSTOPMode(PWR_LOWPOWERREGULATOR_ON, PWR_STOPENTRY_WFI);
SystemClock_Config();       // 唤醒后时钟要重新配置
HAL_ResumeTick();
```

验证：进入 Stop 前翻转 LED，唤醒后再翻转一次，用秒表计时。若闹钟没唤醒，先查 LSE 是否起振、闹钟中断是否使能。

## 深化：未用引脚也要处理

- 悬空输入会因噪声反复翻转，增加功耗；未用引脚应配置为模拟输入或明确上下拉。
- 进入低功耗前关闭不用的外设时钟与 DMA。
- 调试器连接状态下测得的电流通常偏大，量产功耗要用独立供电实测。

> [!TIP] 先设计唤醒，再选模式
> 选了 Standby 却没保存唤醒原因，设备会“醒来不知道自己该干什么”。

## 进阶：备份域与低功耗调试

进入 Standby 后普通 SRAM 内容丢失，但备份寄存器与 RTC 保持。用它记录：

- 上次唤醒原因（RTC / WKUP / 看门狗）；
- 固件版本与启动次数；
- 关键校准参数。

调试低功耗最大的陷阱是**调试器本身**：连接 SWD 时 MCU 往往无法真正进入最低功耗模式，测得的电流偏大。量产功耗必须用独立供电、断开调试器实测。

另一个陷阱是唤醒后时钟：Stop 唤醒后 HSE/PLL 可能需要重新稳定，若立即操作串口会丢首批数据。

## 常见坑

1. RTC 用 LSI 做长期走时
2. 主循环无脑喂狗
3. Standby 唤醒后假设变量还在
4. 未用 GPIO 悬空
5. 带着调试器测待机电流

## 自测题

> [!QUESTION] LSE 与 LSI 分别适合什么？
> LSE 是外部 32.768 kHz 晶振，精度高，适合 RTC；LSI 是内部低速 RC，省元件，适合独立看门狗。

> [!QUESTION] Stop 与 Standby 的核心区别是什么？
> Stop 保留 RAM 与寄存器，唤醒后接着跑；Standby 类似断电重启，只有备份域和 RTC 保持。

> [!QUESTION] 为什么不能在无脑主循环里喂狗？
> 如果任务卡住但主循环仍在跑，喂狗会掩盖故障；应确认关键任务完成后再喂或使用多任务签到。

> [!QUESTION] Standby 唤醒后为什么要读备份寄存器？
> Standby 相当于复位，普通变量丢失；备份寄存器可以记录唤醒原因与必要状态。
