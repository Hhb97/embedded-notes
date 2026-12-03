---
level: 进阶
tags: [51, DS18B20, 单总线, 1-Wire, 时序, CRC]
summary: DS18B20 的开漏单总线结构、复位与读写时隙微秒级时序、12 位温度补码换算、CRC-8 与 51 上位 bit-bang 驱动及排错。
---

# DS18B20 与单总线时序

> [!ABSTRACT] 一句话版本
> - 单总线只有一根 DQ 线，靠开漏加 4.7 kΩ 上拉：器件只会拉低，高电平由电阻拉起。
> - 一切通信都是主机拉低开始的 60 µs 左右时隙：释放得早晚决定写 0 还是写 1，采样点在 15 µs 窗口内。
> - 51 上用 bit-banging 要靠微秒延时，中断打进来就会破坏时序，所以每个时隙要关中断。

## 一、总线的电气结构

DS18B20 的 DQ 脚是开漏输出，外部必须有上拉电阻（常用 4.7 kΩ，线长或器件多时可适当减小，以器件手册为准）。51 的 P3 口是准双向口：往口线写 1 就是「释放」（只剩弱上拉），所以读之前必须先写 1，否则读到的永远是自己拉低的 0。

<figure class="fig">
<svg viewBox="0 0 760 224" class="dg" role="img" aria-label="图 1：单总线的电气结构：开漏加上拉">
<text class="ts" x="380" y="18" text-anchor="middle">一根数据线 + 一个上拉电阻，所有器件都只会「拉低」，由电阻负责「拉高」</text>
<line class="c-w" x1="60" y1="44" x2="320" y2="44"/>
<text class="c-val" x="40" y="40" text-anchor="start">VCC 3～5.5 V</text>
<line class="c-w" x1="300" y1="44" x2="300" y2="66"/>
<rect class="c-sym" x="290" y="66" width="20" height="38"/>
<line class="c-w" x1="300" y1="104" x2="300" y2="130"/>
<circle class="c-dot" cx="300" cy="130" r="3"/>
<text class="c-val" x="326" y="90" text-anchor="start">4.7 kΩ 上拉</text>
<line class="c-w" x1="140" y1="130" x2="640" y2="130"/>
<rect class="c-ic" x="30" y="100" width="110" height="60"/>
<text class="c-title" x="85" y="130" text-anchor="middle">MCU</text>
<text class="ts" x="85" y="150" text-anchor="middle">P3.7 = DQ</text>
<rect class="c-ic" x="430" y="100" width="110" height="60"/>
<text class="c-title" x="485" y="130" text-anchor="middle">DS18B20</text>
<text class="ts" x="485" y="150" text-anchor="middle">开漏输出</text>
<line class="c-w" x1="485" y1="130" x2="485" y2="100"/>
<circle class="c-dot" cx="485" cy="130" r="3"/>
<rect class="c-ic" x="590" y="100" width="110" height="60"/>
<text class="c-title" x="645" y="130" text-anchor="middle">DS18B20 #2</text>
<text class="ts" x="645" y="150" text-anchor="middle">同一根线上可挂多个</text>
<line class="c-w" x1="645" y1="130" x2="645" y2="100"/>
<circle class="c-dot" cx="645" cy="130" r="3"/>
<rect class="bg" x="30" y="184" width="670" height="26"/>
<text class="ts" x="365" y="201" text-anchor="middle">寄生供电：VDD 接 GND，靠 DQ 的上拉电压给内部电容充电；转换期间需要强上拉</text>
</svg>
<figcaption>图 1：器件只拉低不拉高，总线空闲时由上拉电阻保持高电平；多个器件靠 64 位 ROM 码区分</figcaption>
</figure>

**寄生供电**：VDD 与 GND 都接地，靠 DQ 高电平给内部电容充电。转换时电流较大（约 1 mA 量级，以手册为准），4.7 kΩ 供不起，发出 Convert T 后要用 MOS 把 DQ 强上拉到 VCC，持续整个转换时间；初学建议直接接三线，省事可靠。

## 二、复位与存在脉冲

每次通信先复位：主机拉低 ≥ 480 µs，释放；DS18B20 等 15～60 µs 后拉低 60～240 µs，这就是存在脉冲。

<figure class="fig">
<svg viewBox="0 0 760 236" class="dg" role="img" aria-label="图 2：复位脉冲与存在脉冲时序">
<line class="l" x1="60" y1="78" x2="85.6" y2="78"/>
<line class="l" x1="85.6" y1="78" x2="85.6" y2="128"/>
<line class="l" x1="85.6" y1="128" x2="392.8" y2="128"/>
<line class="l" x1="392.8" y1="128" x2="392.8" y2="78"/>
<line class="l" x1="392.8" y1="78" x2="418.4" y2="78"/>
<line class="la" x1="418.4" y1="78" x2="418.4" y2="128"/>
<line class="la" x1="418.4" y1="128" x2="495.2" y2="128"/>
<line class="la" x1="495.2" y1="128" x2="495.2" y2="78"/>
<line class="l" x1="495.2" y1="78" x2="700.0" y2="78"/>
<line class="ld" x1="437.6" y1="50" x2="437.6" y2="138"/>
<text class="ts" x="437.6" y="44" text-anchor="middle">主机采样</text>
<text class="th" x="239.2" y="66" text-anchor="middle">①</text>
<text class="th" x="405.6" y="66" text-anchor="middle">②</text>
<text class="th" x="469.6" y="66" text-anchor="middle">③</text>
<line class="l" x1="85.6" y1="142" x2="392.8" y2="142" marker-end="url(#arr)"/>
<line class="l" x1="392.8" y1="142" x2="85.6" y2="142" marker-end="url(#arr)"/>
<text class="ts" x="239.2" y="162" text-anchor="middle">主机拉低 ≥ 480 µs</text>
<line class="la" x1="418.4" y1="142" x2="495.2" y2="142" marker-end="url(#arr-a)"/>
<line class="la" x1="495.2" y1="142" x2="418.4" y2="142" marker-end="url(#arr-a)"/>
<text class="ta" x="456.8" y="162" text-anchor="middle">60～240 µs</text>
<text class="ts" x="70" y="68" text-anchor="start">DQ 高</text>
<text class="ts" x="70" y="146" text-anchor="start">DQ 低</text>
<text class="ts" x="380" y="192" text-anchor="middle">① 主机拉低后释放，上拉电阻把总线拉高</text>
<text class="ts" x="380" y="210" text-anchor="middle">② DS18B20 等待 15～60 µs</text>
<text class="ts" x="380" y="228" text-anchor="middle">③ 再拉低 60～240 µs 作为存在脉冲；整个复位时隙 ≥ 960 µs</text>
</svg>
<figcaption>图 2：灰线是主机驱动，橙线是 DS18B20 驱动；主机在释放后约 70 µs 采样，低电平说明器件在线</figcaption>
</figure>

主机在释放后约 70 µs 采样：读到 0 说明器件在线，读到 1 说明没有器件（接线、上拉、器件任一环节有问题）。采样结束后还要等够整个时隙（≥ 480 µs）再发命令。

## 三、读写时隙

<figure class="fig">
<svg viewBox="0 0 760 286" class="dg" role="img" aria-label="图 3：写 1、写 0 与读时隙">
<rect class="bg" x="260" y="50" width="360" height="48"/>
<text class="ts" x="440" y="81" text-anchor="middle">从机在此区间采样 15～60 µs</text>
<text class="t" x="20" y="79" text-anchor="start">写 1</text>
<line class="l" x1="110" y1="60" x2="140" y2="60"/>
<line class="l" x1="140" y1="60" x2="140" y2="90"/>
<line class="l" x1="140" y1="90" x2="180" y2="90"/>
<line class="l" x1="180" y1="90" x2="180" y2="60"/>
<line class="l" x1="180" y1="60" x2="700" y2="60"/>
<text class="ts" x="186" y="44" text-anchor="start">低 1～15 µs 就释放</text>
<rect class="bg" x="260" y="120" width="360" height="48"/>
<text class="ts" x="440" y="151" text-anchor="middle">同一区间，读到的是低电平</text>
<text class="t" x="20" y="149" text-anchor="start">写 0</text>
<line class="l" x1="110" y1="130" x2="140" y2="130"/>
<line class="l" x1="140" y1="130" x2="140" y2="160"/>
<line class="l" x1="140" y1="160" x2="636" y2="160"/>
<line class="l" x1="636" y1="160" x2="636" y2="130"/>
<line class="l" x1="636" y1="130" x2="700" y2="130"/>
<text class="ts" x="388" y="114" text-anchor="middle">整个时隙保持低，≥ 60 µs</text>
<text class="t" x="20" y="219" text-anchor="start">读（从机回 0）</text>
<line class="l" x1="110" y1="200" x2="140" y2="200"/>
<line class="l" x1="140" y1="200" x2="140" y2="230"/>
<line class="l" x1="140" y1="230" x2="164" y2="230"/>
<line class="la" x1="164" y1="230" x2="380" y2="230"/>
<line class="la" x1="380" y1="230" x2="380" y2="200"/>
<line class="l" x1="380" y1="200" x2="700" y2="200"/>
<line class="ld" x1="228" y1="188" x2="228" y2="238"/>
<text class="ts" x="236" y="215" text-anchor="start">主机约 11 µs 处采样</text>
<text class="ts" x="164" y="186" text-anchor="start">主机低 ≥ 1 µs</text>
<line class="l" x1="140" y1="252" x2="700" y2="252"/>
<line class="l" x1="140" y1="252" x2="140" y2="258"/>
<text class="ts" x="140" y="276" text-anchor="middle">0 µs</text>
<line class="l" x1="260" y1="252" x2="260" y2="258"/>
<text class="ts" x="260" y="276" text-anchor="middle">15 µs</text>
<line class="l" x1="620" y1="252" x2="620" y2="258"/>
<text class="ts" x="620" y="276" text-anchor="middle">60 µs</text>
<line class="l" x1="700" y1="252" x2="700" y2="258"/>
<text class="ts" x="700" y="276" text-anchor="middle">70 µs</text>
</svg>
<figcaption>图 3：每个时隙都以主机拉低开始、总长不少于 60 µs；差别只在主机何时释放，以及何时采样</figcaption>
</figure>

要点：写 1 在 1～15 µs 内释放；写 0 持续拉低 ≥ 60 µs；读时隙主机拉低 ≥ 1 µs 后释放，并在 15 µs 内采样；每个时隙总长 ≥ 60 µs，时隙之间留 ≥ 1 µs 恢复。数据位**低位在先（LSB first）**。

## 四、命令与暂存器

通信序列永远是「复位 → ROM 命令 → 功能命令 → 数据」。

| 类型 | 命令 | 码 | 作用 |
| --- | --- | --- | --- |
| ROM | Skip ROM | 0xCC | 跳过寻址，只有 1 个器件时用 |
| ROM | Match ROM | 0x55 | 后跟 64 位 ROM 码，选中指定器件 |
| ROM | Search ROM | 0xF0 | 枚举总线上所有器件 |
| 功能 | Convert T | 0x44 | 启动一次温度转换 |
| 功能 | Read Scratchpad | 0xBE | 读 9 字节暂存器 |
| 功能 | Write Scratchpad | 0x4E | 写 TH、TL、配置 |

64 位 ROM 码 = 8 位家族码（DS18B20 为 0x28）+ 48 位序列号 + 8 位 CRC。Search ROM 的思路是逐位读「该位」和「该位的反码」：两者都是 0 表示器件在这一位上有分歧，主机选一个分支走下去，下一轮再选另一个，直到枚举完。

暂存器 9 字节：byte0 温度低字节、byte1 温度高字节、byte2 TH、byte3 TL、byte4 配置、byte5～7 保留、byte8 为前 8 字节的 CRC。

## 五、温度换算：补码与分辨率

温度是 16 位补码，12 位分辨率时 1 LSB = 0.0625 °C，高 5 位是符号扩展。直接当成有符号 16 位数乘 0.0625 即可（上电默认值 0x0550 = +85 °C）：

| 原始值（高:低） | 十进制（补码） | × 0.0625 |
| --- | --- | --- |
| 0x07D0 | +2000 | +125 °C |
| 0x0191 | +401 | +25.0625 °C |
| 0xFF5E | 65374 − 65536 = −162 | −10.125 °C |
| 0xFC90 | 64656 − 65536 = −880 | −55 °C |

分辨率由配置字节决定，分辨率越高转换越慢：

| 分辨率 | 配置字节 | 1 LSB | 最长转换时间 |
| --- | --- | --- | --- |
| 9 位 | 0x1F | 0.5 °C | 93.75 ms |
| 10 位 | 0x3F | 0.25 °C | 187.5 ms |
| 11 位 | 0x5F | 0.125 °C | 375 ms |
| 12 位 | 0x7F | 0.0625 °C | 750 ms |

**CRC-8**（多项式 x⁸ + x⁵ + x⁴ + 1，初值 0，按位反射实现时的常数是 0x8C）用来发现读取出错：从 byte0 到 byte8 逐字节送进 CRC 移位寄存器，算完结果为 0 才可信；校验失败就丢弃本次数据重读。

## 六、51 上的 bit-bang 驱动（概念示意）

```c
#include <reg51.h>
#include <intrins.h>
typedef unsigned char u8;
typedef unsigned int  u16;
sbit DQ = P3^7;                        // 外部 4.7 kΩ 上拉
void delay_us(u16 n);                  // 必须用示波器校准，见下文

bit ow_reset(void) {                   // 返回 1 = 有存在脉冲
    bit ok;
    DQ = 0;  delay_us(500);            // 拉低 ≥ 480 µs（这段允许被中断拉长）
    EA = 0;
    DQ = 1;  delay_us(70);             // 释放，等 70 µs 再采样
    ok = !DQ;
    EA = 1;
    delay_us(430);                     // 补足 ≥ 480 µs 的复位时隙
    return ok;
}
static void ow_write_bit(bit b) {
    EA = 0;
    DQ = 0;  delay_us(2);              // 低 1～15 µs 内释放才算写 1
    if (b) DQ = 1;                     // 写 0 则继续拉低
    delay_us(60);
    DQ = 1;  EA = 1;                   // 时隙末尾一定释放
    delay_us(2);                       // 恢复时间
}
static bit ow_read_bit(void) {
    bit b;
    EA = 0;
    DQ = 0;  delay_us(2);
    DQ = 1;  delay_us(8);              // 释放后在 15 µs 窗口内采样
    b = DQ;
    EA = 1;
    delay_us(55);                      // 凑满时隙
    return b;
}
void ow_write_byte(u8 d) { u8 i; for (i = 0; i < 8; i++) { ow_write_bit(d & 1); d >>= 1; } }
u8 ow_read_byte(void) { u8 i, d = 0; for (i = 0; i < 8; i++) { d >>= 1; if (ow_read_bit()) d |= 0x80; } return d; }
```

在此之上读温度（`delay_ms` 为自备的毫秒延时）：

```c
int ds18b20_x100(void) {               // 返回 0.01 °C 为单位，失败返回 -32768
    u8 lo, hi;
    if (!ow_reset()) return -32768;
    ow_write_byte(0xCC);  ow_write_byte(0x44);      // Skip ROM + Convert T
    delay_ms(750);                                  // 12 位最长 750 ms
    if (!ow_reset()) return -32768;
    ow_write_byte(0xCC);  ow_write_byte(0xBE);      // Skip ROM + Read Scratchpad
    lo = ow_read_byte();  hi = ow_read_byte();
    ow_reset();                                     // 只要前 2 字节，复位提前结束
    return (int)((long)(((int)hi << 8) | lo) * 25 / 4);   // × 0.0625 × 100，用 long 防 16 位溢出
}
```

## 例子：读到 `5E FF`，温度是多少

lo = 0x5E、hi = 0xFF，拼成 `0xFF5E`，当有符号 16 位数是 −162。

```text
−162 × 0.0625 = −10.125 °C
代码：(long)(−162) × 25 / 4 = −4050 / 4 = −1012（C 语言向零取整）→ −10.12 °C
```

若直接 `raw * 25`：+125 °C 对应 2000 × 25 = 50000，超过 C51 的 16 位 `int` 上限 32767 而溢出，所以先转 `long`。

## 深化：微秒延时与中断为什么互相打架

11.0592 MHz 的 12T 51，一个机器周期约 1.085 µs，60 µs 只有 55 个周期，函数调用的 `LCALL`/`RET` 本身就占几个周期。可靠做法是：先写个循环延时，用示波器看 DQ 实际的低电平宽度，再调整 `delay_us` 的系数；换晶振、换优化等级或换成 1T 的 STC 单片机，都要重新校准。

中断更致命：写 1 要求低电平在 15 µs 内结束，若这时恰好进了 30 µs 的定时器中断，低电平被拉长，从机会把它读成 0；读时隙里中断会让主机错过 15 µs 采样窗口。所以代码在每个时隙内关中断（约 65 µs），时隙之间开中断；这样 1 ms 的定时器节拍最多被推迟 65 µs，通常可接受。

## 常见坑

| 现象 | 常见原因 |
| --- | --- |
| 复位后没有存在脉冲 | 没接上拉或阻值过大；DQ 脚接错；器件接反（VDD 与 GND 反接会发烫） |
| 一直读到 85 °C | 读的是上电默认值：没等转换完就读，或寄生供电没有强上拉，或 `Convert T` 没发出去 |
| 读到 0xFFFF（−0.0625 °C）或 0 | 总线上没有器件，读时隙读到的全是 1；或 DQ 被短路到地 |
| 偶发错误值 | 中断插进时隙；线太长；没做 CRC 校验；上拉太大（如 47 kΩ）边沿慢、太小（如 100 Ω）器件拉不低 |

## 自测题

> [!QUESTION] 单总线为什么需要上拉电阻？
> 器件是开漏输出，只能拉低、不能输出高电平；总线空闲和释放后的高电平都由上拉电阻提供。

> [!QUESTION] 写 1 和写 0 在波形上的区别是什么？
> 都以主机拉低开始。写 1：1～15 µs 内就释放；写 0：持续拉低 ≥ 60 µs。从机在 15～60 µs 之间采样决定位值。

> [!QUESTION] 0xFC90 对应多少摄氏度？
> 0xFC90 = 64656，作为 16 位补码是 64656 − 65536 = −880；−880 × 0.0625 = −55 °C，是 DS18B20 的下限。

> [!QUESTION] 为什么温度总是 85 °C？
> 85 °C（0x0550）是上电默认值：没等够转换时间（12 位最长 750 ms）就读暂存器，或寄生供电转换期间没有强上拉导致转换没做完。

