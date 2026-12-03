---
level: 进阶
tags: [项目, 数据采集, SD卡, FatFs, RTC, 掉电保护, 超级电容]
summary: 一个完整的数据采集器小项目：定时采样加 RTC 时间戳，经 SPI 与 FatFs 写 CSV 到 SD 卡，并解决 f_sync 取舍、掉电保持时间计算、按天分文件和缺卡处理。
---

# 数据采集器：SD 卡、RTC 与掉电保护

> [!ABSTRACT] 一句话版本
> - 采样任务和写卡任务用队列解耦：SD 卡偶尔卡几十毫秒，采样节拍不能乱。
> - `f_write` 只写进 RAM 缓冲，`f_sync` 才真正落盘；同步太勤增加写入量，太懒掉电丢数据，折中是「每 N 条或每 N 秒一次」。
> - 掉电保护 = 提前检测（看电压输入侧）+ 保持时间（电容）+ 在窗口内完成 `f_sync` 与 `f_close`，窗口大小可以算出来。

## 一、需求与硬件方案

做一台独立运行的温度与电压记录仪：每秒采 1 次温度与电池电压，附带 RTC 时间，追加成一行 CSV 写到 SD 卡，拔电不丢已有数据，一天一个文件。

<figure class="fig">
<svg viewBox="0 0 760 350" class="dg" role="img" aria-label="图 1：数据采集器硬件框图，传感器、RTC、SD 卡与带掉电检测的电源链">
<rect class="b1" x="30" y="36" width="190" height="44" rx="9"/>
<text class="t" x="125" y="58" text-anchor="middle" dominant-baseline="middle">温度传感器（ADC）</text>
<rect class="b1" x="30" y="110" width="190" height="44" rx="9"/>
<text class="t" x="125" y="132" text-anchor="middle" dominant-baseline="middle">电压分压 → ADC</text>
<rect class="b3" x="30" y="184" width="190" height="44" rx="9"/>
<text class="t" x="125" y="206" text-anchor="middle" dominant-baseline="middle">RTC + 纽扣电池 VBAT</text>
<rect class="b2" x="290" y="100" width="180" height="90" rx="10"/>
<text class="th" x="380" y="134" text-anchor="middle" dominant-baseline="middle">STM32 MCU</text>
<text class="ts" x="380" y="158" text-anchor="middle" dominant-baseline="middle">FreeRTOS · FatFs</text>
<rect class="b4" x="540" y="36" width="190" height="44" rx="9"/>
<text class="t" x="635" y="58" text-anchor="middle" dominant-baseline="middle">SD 卡座 SPI + CD</text>
<rect class="b" x="540" y="110" width="190" height="44" rx="9"/>
<text class="t" x="635" y="132" text-anchor="middle" dominant-baseline="middle">状态 LED / 调试串口</text>
<line class="l" x1="220" y1="58" x2="300" y2="110" marker-end="url(#arr)"/>
<line class="l" x1="220" y1="132" x2="290" y2="132" marker-end="url(#arr)"/>
<line class="l" x1="220" y1="206" x2="300" y2="180" marker-end="url(#arr)"/>
<line class="l" x1="470" y1="110" x2="540" y2="64" marker-end="url(#arr)"/>
<line class="l" x1="470" y1="140" x2="540" y2="136" marker-end="url(#arr)"/>
<text class="ts" x="530" y="96" text-anchor="middle" dominant-baseline="middle">SPI</text>
<rect class="b" x="30" y="262" width="100" height="40" rx="8"/>
<text class="t" x="80" y="282" text-anchor="middle" dominant-baseline="middle">5 V 输入</text>
<rect class="b3" x="160" y="262" width="110" height="40" rx="8"/>
<text class="t" x="215" y="282" text-anchor="middle" dominant-baseline="middle">肖特基二极管</text>
<rect class="b3" x="300" y="262" width="130" height="40" rx="8"/>
<text class="t" x="365" y="282" text-anchor="middle" dominant-baseline="middle">储能电容</text>
<rect class="b" x="460" y="262" width="110" height="40" rx="8"/>
<text class="t" x="515" y="282" text-anchor="middle" dominant-baseline="middle">LDO 3.3 V</text>
<line class="l" x1="130" y1="282" x2="160" y2="282" marker-end="url(#arr)"/>
<line class="l" x1="270" y1="282" x2="300" y2="282" marker-end="url(#arr)"/>
<line class="l" x1="430" y1="282" x2="460" y2="282" marker-end="url(#arr)"/>
<line class="l" x1="490" y1="262" x2="450" y2="190" marker-end="url(#arr)"/>
<line class="ld" x1="145" y1="262" x2="310" y2="190" marker-end="url(#arr-a)"/>
<text class="ta" x="120" y="246" text-anchor="middle" dominant-baseline="middle">掉电检测 → EXTI</text>
<rect class="bg" x="20" y="316" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="329" text-anchor="middle" dominant-baseline="middle">掉电检测取在二极管之前的输入侧，电容在二极管之后，断电后只供 MCU 与 SD 卡</text>
</svg>
<figcaption>图 1：硬件框图，掉电检测接输入侧，储能电容隔着二极管，保证断电后电量不倒灌</figcaption>
</figure>

要点：RTC 用 MCU 的 VBAT 引脚接纽扣电池（或外部 DS3231），主电源掉了时间也不丢，参见 [RTC、看门狗与低功耗](#/periph/rtc-lp)；SD 卡用 SPI 模式，最省引脚；SD 卡座的卡检测（CD）脚接一个 IO，用来发现拔卡。

## 二、软件结构：采样任务、队列与记录任务

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：采样任务经队列把记录交给记录任务，掉电中断插队发送停机消息">
<rect class="b1" x="30" y="60" width="170" height="50" rx="9"/>
<text class="t" x="115" y="78" text-anchor="middle" dominant-baseline="middle">采样任务 1 Hz</text>
<text class="ts" x="115" y="98" text-anchor="middle" dominant-baseline="middle">vTaskDelayUntil</text>
<rect class="b3" x="260" y="60" width="140" height="50" rx="9"/>
<text class="t" x="330" y="78" text-anchor="middle" dominant-baseline="middle">Queue</text>
<text class="ts" x="330" y="98" text-anchor="middle" dominant-baseline="middle">16 条 record_t</text>
<rect class="b2" x="460" y="60" width="150" height="50" rx="9"/>
<text class="t" x="535" y="78" text-anchor="middle" dominant-baseline="middle">记录任务</text>
<text class="ts" x="535" y="98" text-anchor="middle" dominant-baseline="middle">FatFs 写卡</text>
<rect class="b4" x="660" y="60" width="80" height="50" rx="9"/>
<text class="t" x="700" y="85" text-anchor="middle" dominant-baseline="middle">SD 卡</text>
<line class="l" x1="200" y1="85" x2="260" y2="85" marker-end="url(#arr)"/>
<line class="l" x1="400" y1="85" x2="460" y2="85" marker-end="url(#arr)"/>
<line class="l" x1="610" y1="85" x2="660" y2="85" marker-end="url(#arr)"/>
<rect class="b" x="30" y="170" width="170" height="44" rx="9"/>
<text class="t" x="115" y="192" text-anchor="middle" dominant-baseline="middle">RTC · ADC · 温度</text>
<line class="l" x1="115" y1="170" x2="115" y2="112" marker-end="url(#arr)"/>
<rect class="b5" x="260" y="170" width="140" height="44" rx="9"/>
<text class="t" x="330" y="192" text-anchor="middle" dominant-baseline="middle">掉电 EXTI ISR</text>
<line class="la" x1="330" y1="170" x2="330" y2="112" marker-end="url(#arr-a)"/>
<text class="ta" x="395" y="140" text-anchor="start" dominant-baseline="middle">插队发送 STOP</text>
<rect class="bg" x="20" y="242" width="720" height="26" rx="7"/>
<text class="ts" x="380" y="255" text-anchor="middle" dominant-baseline="middle">采样节拍不被写卡阻塞；STOP 消息排到队首，记录任务立刻收尾，不用等超时</text>
</svg>
<figcaption>图 2：采样任务与记录任务靠队列解耦，掉电中断把 STOP 消息插到队首</figcaption>
</figure>

为什么要拆两个任务：SD 卡写入偶尔会遇到内部擦除或垃圾回收，一次 `f_write` 可能卡几十毫秒（极端到数百毫秒，以卡为准）。如果采样与写卡在同一个循环，采样节拍就会抖动。队列相当于一个[环形缓冲](#/rtos/ringbuffer)，吸收这段停顿：16 条 × 1 秒 = 16 秒的缓冲，足够卡短暂卡顿或重新挂载。

```c
typedef struct {
    uint8_t  kind;                      /* 0=数据 1=STOP 掉电 */
    uint8_t  yy, mo, dd, hh, mi, ss;    /* RTC 时间，yy 为 2000 年起的偏移 */
    int16_t  temp_c100;                 /* 0.01 度 */
    uint16_t vbat_mv;
} record_t;
static QueueHandle_t q_rec;             /* xQueueCreate(16, sizeof(record_t)) */

void sample_task(void *arg) {
    TickType_t t0 = xTaskGetTickCount();
    for (;;) {
        record_t r = { .kind = 0 };
        RTC_TimeTypeDef t; RTC_DateTypeDef d;
        HAL_RTC_GetTime(&hrtc, &t, RTC_FORMAT_BIN);
        HAL_RTC_GetDate(&hrtc, &d, RTC_FORMAT_BIN);    /* 必须在 GetTime 之后调用 */
        r.yy = d.Year; r.mo = d.Month; r.dd = d.Date;
        r.hh = t.Hours; r.mi = t.Minutes; r.ss = t.Seconds;
        r.temp_c100 = read_temp_c100();  r.vbat_mv = read_vbat_mv();
        xQueueSend(q_rec, &r, 0);        /* 满了就丢，不阻塞采样 */
        vTaskDelayUntil(&t0, pdMS_TO_TICKS(1000));      /* 绝对节拍，不累积误差 */
    }
}
```

## 三、FatFs 写 SD 与 `f_sync` 的取舍

FatFs（ChaN 的 FAT 文件系统模块）用 `diskio.c` 里的 `disk_initialize / disk_read / disk_write` 对接 SPI 的 SD 驱动；它需要 `get_fattime()` 给新建 / 修改的文件打时间戳（`FF_FS_NORTC == 0` 时），把 RTC 接进去，文件管理器里看到的修改时间才对：

```c
DWORD get_fattime(void) {                 /* 位域：年(自1980)7 位、月4、日5、时5、分6、秒/2 为5 位 */
    RTC_TimeTypeDef t; RTC_DateTypeDef d;
    HAL_RTC_GetTime(&hrtc, &t, RTC_FORMAT_BIN);
    HAL_RTC_GetDate(&hrtc, &d, RTC_FORMAT_BIN);
    return ((DWORD)(d.Year + 20) << 25) | ((DWORD)d.Month << 21) | ((DWORD)d.Date << 16)
         | ((DWORD)t.Hours << 11) | ((DWORD)t.Minutes << 5) | (t.Seconds >> 1);
}
```

写一行 CSV（固定 64 字节，末尾补空格再换行，便于估算和掉电后截断恢复）：

```c
static FATFS fs; static FIL fil; static uint8_t mounted, n_since_sync;

static FRESULT log_line(const record_t *r) {
    char body[64], line[65]; UINT bw;
    snprintf(body, sizeof body, "20%02u-%02u-%02u %02u:%02u:%02u,%d.%02d,%u",
             r->yy, r->mo, r->dd, r->hh, r->mi, r->ss,
             r->temp_c100 / 100, abs(r->temp_c100) % 100, r->vbat_mv);
    snprintf(line, sizeof line, "%-63s\n", body);        /* 正好 64 字节 */
    FRESULT fr = f_write(&fil, line, 64, &bw);
    if (fr == FR_OK && bw != 64) fr = FR_DISK_ERR;       /* 写不全，多半是卡满 */
    if (fr == FR_OK && ++n_since_sync >= 10) {           /* 每 10 条落盘一次 */
        fr = f_sync(&fil); n_since_sync = 0;
    }
    return fr;
}
```

`f_write` 只把数据放进文件对象内部的 512 字节扇区缓冲，满了才写卡；目录项里的文件大小要等 `f_sync` 或 `f_close` 才更新。**不 sync 就掉电：缓冲里最多约 7 条丢失，目录项没更新，文件大小可能还是旧值，严重时 FAT 链也不一致。** 反过来每条都 `f_sync`，每次要写数据扇区 + 目录扇区（+ 可能的 FAT 扇区），实际写入量是有效数据的十几倍，卡内部的擦写与垃圾回收压力也变大。折中见下面的例子。

## 四、文件轮转与缺卡处理

**按天轮转**：FatFs 默认关闭长文件名（`FF_USE_LFN = 0`），只能用 8.3 名字，`20261203.CSV` 刚好 8+3。检测到日期变化，就 `f_close` 当前文件，`f_open(&fil, name, FA_WRITE | FA_OPEN_APPEND)` 打开新文件（不存在则创建，已存在则追加，重启后续写同一天文件也正常），文件大小为 0 时先写表头 `time,temp_c,vbat_mv`。

**缺卡 / 坏卡**：`f_mount(&fs, "", 1)` 返回 `FR_NOT_READY`、`FR_DISK_ERR`、`FR_NO_FILESYSTEM` 等都要当正常情况处理：

- 采样继续，记录任务停止写卡，队列放不下就丢弃最老的并计数；
- LED 以固定节奏闪烁提示「无卡」，每 5 秒重试挂载一次；
- 写操作返回错误时 `f_close` + 标记未挂载，走同一套重新挂载流程，**不要让故障卡卡死整个系统**；
- 重新挂载成功后，先检查当天文件长度是否 64 的整数倍，不是就 `f_lseek` 到整数倍位置再 `f_truncate`，去掉掉电时写了一半的行。

对于重要但不常改的文件（如配置 `CFG.TXT`），用「写临时再改名」：写 `CFG.TMP` → `f_sync` → `f_unlink` 旧文件 → `f_rename` 成 `CFG.TXT`。FatFs 的 `f_rename` 在目标已存在时会失败，所以要先删；删与改名之间若断电，只剩 `.TMP`，启动时检查并恢复。日志本身是追加写，用上面的「整数倍截断」就够。

## 五、掉电保护：检测、保持、收尾

三件事缺一不可：

1. **提前发现**：在二极管之前监测输入电压（分压后接比较器，输出到 EXTI 引脚）。如果只监测稳压之后的 3.3 V，LDO 输出一直稳到最后一刻，没有预警时间。STM32 的 PVD 也可以（`HAL_PWR_ConfigPVD()`、`HAL_PWR_EnablePVD()`，回调 `HAL_PWR_PVDCallback()`），但它监测的是 VDD，预警时间短，阈值档位以所用型号手册为准；
2. **有足够保持时间**：储能电容让电压从检测阈值降到 LDO 掉出稳压之间的时间，足够完成收尾；
3. **ISR 只发信号**：在中断里做 `f_sync` 是错的（FatFs 不可重入，SPI 传输要几毫秒），只能发一个消息，让记录任务收尾。

<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 3：掉电时间线，输入电压下降触发检测，电容维持稳压期间完成 f_sync 与 f_close">
<text class="t" x="108" y="100" text-anchor="end" dominant-baseline="middle">电压</text>
<text class="t" x="108" y="218" text-anchor="end" dominant-baseline="middle">MCU 动作</text>
<line class="ld" x1="120" y1="75" x2="740" y2="75"/>
<text class="ts" x="730" y="64" text-anchor="end" dominant-baseline="middle">检测阈值 4.5 V</text>
<line class="ld" x1="120" y1="115" x2="740" y2="115"/>
<text class="ts" x="730" y="104" text-anchor="end" dominant-baseline="middle">LDO 下限 3.8 V</text>
<line class="l" x1="120" y1="150" x2="740" y2="150"/>
<line class="l" x1="120" y1="50" x2="200" y2="50"/>
<line class="l" x1="200" y1="50" x2="260" y2="150"/>
<text class="ts" x="285" y="140" text-anchor="start" dominant-baseline="middle">Vin（二极管前）</text>
<line class="la" x1="200" y1="50" x2="560" y2="115"/>
<line class="la" x1="560" y1="115" x2="600" y2="150"/>
<text class="ta" x="385" y="72" text-anchor="start" dominant-baseline="middle">电容电压</text>
<line class="ld" x1="215" y1="40" x2="215" y2="240"/>
<line class="ld" x1="560" y1="40" x2="560" y2="240"/>
<line class="la" x1="217" y1="175" x2="558" y2="175" marker-end="url(#arr-a)"/>
<text class="ta" x="388" y="190" text-anchor="middle" dominant-baseline="middle">保持时间 t_hold = C·ΔV / I</text>
<rect class="b3" x="215" y="204" width="40" height="30" rx="4"/>
<text class="ts" x="235" y="219" text-anchor="middle" dominant-baseline="middle">标志</text>
<rect class="b2" x="255" y="204" width="230" height="30" rx="4"/>
<text class="ts" x="370" y="219" text-anchor="middle" dominant-baseline="middle">停采样 → f_sync → f_close</text>
<rect class="b" x="485" y="204" width="75" height="30" rx="4"/>
<text class="ts" x="522" y="219" text-anchor="middle" dominant-baseline="middle">停机</text>
<text class="ts" x="215" y="254" text-anchor="middle" dominant-baseline="middle">t1 检测到</text>
<text class="ts" x="560" y="254" text-anchor="middle" dominant-baseline="middle">t2 稳压失效</text>
<text class="ts" x="150" y="40" text-anchor="middle" dominant-baseline="middle">断电瞬间</text>
<rect class="bg" x="20" y="262" width="720" height="22" rx="7"/>
<text class="ts" x="380" y="273" text-anchor="middle" dominant-baseline="middle">收尾必须在 t2 之前完成，并留出余量；电容越大，窗口越宽</text>
</svg>
<figcaption>图 3：掉电时间线，t1 检测到输入跌落，电容把稳压维持到 t2，收尾动作必须塞进这个窗口</figcaption>
</figure>

```c
void EXTI9_5_IRQHandler(void) {                      /* PF 引脚；线号按所选引脚 */
    if (__HAL_GPIO_EXTI_GET_IT(PF_Pin)) {
        __HAL_GPIO_EXTI_CLEAR_IT(PF_Pin);
        record_t stop = { .kind = 1 };
        BaseType_t woken = pdFALSE;
        xQueueSendToFrontFromISR(q_rec, &stop, &woken);   /* 插队，立刻唤醒 */
        portYIELD_FROM_ISR(woken);
    }   /* 该中断优先级要不高于 configMAX_SYSCALL_INTERRUPT_PRIORITY 的限制 */
}
```

记录任务收到 `kind == 1`：停止取数据，`f_close` → `f_mount(NULL, "", 0)` 卸载 → 关掉 LED、屏幕等负载 → 进入停机，**不要再写任何东西**。

## 例子：算数据量、寿命与保持电容

**数据量**：64 字节 / 秒 × 86 400 秒 = **5 529 600 字节 / 天 ≈ 5.27 MiB / 天**，一年约 1.88 GiB。一张 32 GB 卡理论上能记 5 000 多天，单天文件远小于 FAT32 的 4 GiB 上限。

**写入量与同步策略**：每条 `f_sync` 约要写 2~3 个 512 字节扇区 ≈ 1~1.5 KB / 秒 ≈ 86~130 MB / 天，是有效数据的约 16~24 倍；改为每 10 条同步，额外写入降到约 1/10，最坏掉电丢 10 条（10 秒数据）；每 60 秒同步最坏丢 60 条。有了掉电保护窗口之后，可以把常规同步放宽到 10~60 秒，掉电时再强制同步一次。卡的真实寿命取决于闪存类型与内部磨损均衡，量化以卡的手册为准；对本项目而言更现实的风险是「写到一半断电导致文件系统不一致」，而不是磨穿。

**保持电容**：假设掉电时整机负载 150 mA（MCU 约 30 mA + 写卡峰值约 100 mA 量级，以卡手册为准，加 LED），写卡最坏收尾预算 t = 300 ms。检测阈值 4.5 V，LDO 需要输入 ≥ 3.8 V，可用压降 ΔV = 4.5 − 3.8 = 0.7 V：

`C = I · t / ΔV = 0.15 × 0.3 / 0.7 ≈ 0.064 F`，取 0.1 F（100 mF）并留余量。

对照：只用 4 700 µF 电解时 `t = C·ΔV / I = 4.7e-3 × 0.7 / 0.15 ≈ 22 ms`，只够一次小写入，不够 `f_sync` 的最坏情况。若进入收尾后关闭所有无关负载，电流降到 60 mA，同样 0.1 F 的保持时间可到 `0.1 × 0.7 / 0.06 ≈ 1.2 s`。超级电容的内阻（ESR）可能很大，150 mA 电流时会有 `ΔV = I × ESR` 的额外压降（ESR 为 10 Ω 就是 1.5 V，窗口直接归零），所以要选低 ESR 型号，或超级电容并联大电解，并实际测量跌落曲线。

## 深化：为什么「检测在输入侧」比「PVD 看 VDD」更可靠

PVD 看的是 3.3 V 的 VDD，而 LDO 在输入电容的支持下会把 3.3 V 稳到最后；等 VDD 开始掉时，剩下的时间往往只有几百微秒，来不及 `f_sync`。输入侧检测则把「电压开始下降」这个事件前移到 5 V 掉到 4.5 V 的时刻，窗口 = 电容从 4.5 V 放电到 3.8 V 的时间。代价是需要一个比较器或带阈值的分压电路，并注意阈值要有迟滞，防止输入纹波、电机启动造成的瞬间跌落误触发停机；误触发后的恢复策略（电压回升后重新挂载）也要设计，否则一次电压抖动就让设备永久停止记录。

## 常见坑

1. 在 ISR 里调用 `f_sync` / `f_write`，FatFs 不可重入，与任务内的 FatFs 调用冲突导致文件系统损坏。
2. 完全不 `f_sync`，掉电后文件大小是旧值，数据「消失」。
3. 采样与写卡放同一个循环，卡一卡顿，采样时间戳就跳秒。
4. 缺卡或拔卡没处理，`f_write` 返回错误后继续写，系统卡死或反复复位。
5. 日期用 `HAL_RTC_GetDate` 在 `GetTime` 之前调用，日期读数不更新（HAL 要求先 GetTime 再 GetDate）。
6. 用 `snprintf` 打印浮点却没开 newlib-nano 的浮点打印支持，输出为空；上面用整数拆分避开了这个问题。
7. 超级电容 ESR 太大，负载一起来电压就掉穿，实测保持时间远小于计算值。

## 自测题

> [!QUESTION] 64 字节记录每秒一条，一天、一年各多少数据？
> 64 × 86 400 = 5 529 600 B ≈ 5.27 MiB / 天；一年约 5 529 600 × 365 ≈ 2.02 GB（约 1.88 GiB）。

> [!QUESTION] 掉电保持电容要多大？条件：负载 150 mA，收尾预算 300 ms，可用压降 0.7 V。
> C = I·t / ΔV = 0.15 × 0.3 / 0.7 ≈ 0.064 F，实际取 0.1 F 并留余量；还要核对电容 ESR 带来的压降。

> [!QUESTION] 为什么掉电收尾不能放在中断服务程序里做？
> `f_sync` 要多次 SPI 传输（几毫秒到更久），中断里阻塞会拖垮系统；FatFs 不可重入，ISR 与任务同时调用会破坏文件系统。正确做法是 ISR 只发消息，记录任务收尾。

> [!QUESTION] `f_write` 返回 `FR_OK` 就表示数据已经安全写进 SD 卡了吗？
> 不是。数据先进入 FatFs 的扇区缓冲，满 512 字节才写卡，目录项大小要在 `f_sync` 或 `f_close` 才更新；掉电前未同步的数据和文件大小都可能丢失。

> [!QUESTION] 为什么记录用固定 64 字节长度有好处？
> 便于估算容量；掉电后只需把文件截断到 64 的整数倍就能去掉半行，不需要扫描解析整个文件。
