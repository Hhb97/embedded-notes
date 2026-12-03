---
level: 进阶
tags: [51, I2C, AT24C02, EEPROM, bit-bang, 页写, ACK 轮询]
summary: 在 8051 上用两根 GPIO 模拟 I2C：START/STOP/ACK 时序、AT24C02 的地址与页写、写周期轮询、上拉取值与总线挂死恢复。
---

# 软件模拟 I2C 与 AT24C02

> [!ABSTRACT] 一句话版本
> - 经典 8051 没有 I2C 外设，用两根 GPIO 按时序翻转即可：SCL 低时改 SDA，SCL 高时读 SDA。
> - AT24C02 共 256 字节、页大小 8 字节；写入后要等写周期（约 5 ms），用「ACK 轮询」判断；页写越界会回绕覆盖。
> - 上拉电阻、时钟延展和总线挂死恢复，是软件 I2C 稳定运行的三个细节。

## 一、为什么要软件模拟

经典 8051 没有硬件 I2C，而 AT24C02、时钟芯片、传感器大多走 I2C。软件模拟（bit-banging）的好处是任意两个 IO 都能用，速度几十 kHz 足够；代价是占用 CPU、时序靠延时。I2C 比单总线宽容：中断最多让某个半周期变长，只要不在 SCL 为高时改 SDA，通信就不会出错。总线通识见 [I2C 与 SPI 总线](#/periph/i2c-spi)，存储选型见 [Flash、EEPROM 与数据存储](#/periph/storage)。

## 二、START、STOP 与 ACK

<figure class="fig">
<svg viewBox="0 0 760 210" class="dg" role="img" aria-label="图 1：I2C 的 START、数据位、ACK 与 STOP 时序">
<text class="tb" x="30" y="69" text-anchor="start">SCL</text>
<text class="tb" x="30" y="141" text-anchor="start">SDA</text>
<line class="l" x1="60" y1="50" x2="130" y2="50"/>
<line class="l" x1="130" y1="80" x2="130" y2="50"/>
<line class="l" x1="130" y1="80" x2="170" y2="80"/>
<line class="l" x1="170" y1="80" x2="170" y2="50"/>
<line class="l" x1="170" y1="50" x2="210" y2="50"/>
<line class="l" x1="210" y1="80" x2="210" y2="50"/>
<line class="l" x1="210" y1="80" x2="250" y2="80"/>
<line class="l" x1="250" y1="80" x2="250" y2="50"/>
<line class="l" x1="250" y1="50" x2="290" y2="50"/>
<line class="l" x1="290" y1="80" x2="290" y2="50"/>
<line class="l" x1="290" y1="80" x2="370" y2="80"/>
<line class="l" x1="370" y1="80" x2="370" y2="50"/>
<line class="l" x1="370" y1="50" x2="410" y2="50"/>
<line class="l" x1="410" y1="80" x2="410" y2="50"/>
<line class="l" x1="410" y1="80" x2="450" y2="80"/>
<line class="l" x1="450" y1="80" x2="450" y2="50"/>
<line class="l" x1="450" y1="50" x2="490" y2="50"/>
<line class="l" x1="490" y1="80" x2="490" y2="50"/>
<line class="l" x1="490" y1="80" x2="530" y2="80"/>
<line class="l" x1="530" y1="80" x2="530" y2="50"/>
<line class="l" x1="530" y1="50" x2="700" y2="50"/>
<line class="l" x1="60" y1="122" x2="100" y2="122"/>
<line class="l" x1="100" y1="152" x2="100" y2="122"/>
<line class="l" x1="100" y1="152" x2="155" y2="152"/>
<line class="l" x1="155" y1="152" x2="155" y2="122"/>
<line class="l" x1="155" y1="122" x2="235" y2="122"/>
<line class="l" x1="235" y1="152" x2="235" y2="122"/>
<line class="l" x1="235" y1="152" x2="355" y2="152"/>
<line class="l" x1="355" y1="152" x2="355" y2="122"/>
<line class="l" x1="355" y1="122" x2="435" y2="122"/>
<line class="l" x1="435" y1="152" x2="435" y2="122"/>
<line class="la" x1="435" y1="152" x2="500" y2="152"/>
<line class="l" x1="500" y1="152" x2="560" y2="152"/>
<line class="l" x1="560" y1="152" x2="560" y2="122"/>
<line class="l" x1="560" y1="122" x2="700" y2="122"/>
<text class="ta" x="100" y="38" text-anchor="middle">START</text>
<text class="ta" x="560" y="38" text-anchor="middle">STOP</text>
<text class="ts" x="180" y="176" text-anchor="middle">D7 = 1</text>
<text class="ts" x="260" y="176" text-anchor="middle">D6 = 0</text>
<text class="ts" x="330" y="176" text-anchor="middle">· · ·</text>
<text class="ts" x="380" y="176" text-anchor="middle">D0 = 1</text>
<text class="ta" x="460" y="176" text-anchor="middle">ACK（从机拉低）</text>
<text class="ts" x="380" y="200" text-anchor="middle">数据：SCL 为低时 SDA 才能变，SCL 为高时 SDA 必须稳定（此时采样）</text>
</svg>
<figcaption>图 1：SDA 在 SCL 为高时下降是 START、上升是 STOP；第 9 个时钟是应答位</figcaption>
</figure>

标准模式（100 kHz）的主要时间下限（I2C 规范，具体器件以手册为准）：tLOW ≥ 4.7 µs、tHIGH ≥ 4.0 µs、START 与 STOP 的建立时间 ≥ 4.0～4.7 µs、STOP 到下一个 START 空闲 ≥ 4.7 µs，所以软件延时里每个半周期约 5 µs。

ACK：发送方发完 8 位后释放 SDA，接收方在第 9 个时钟把 SDA 拉低表示收到（ACK）；SDA 保持高即 NACK。主机读数据时，发完最后一个字节要故意发 NACK，告诉从机别再送了。

## 三、AT24C02：地址与读写序列

AT24C02 容量 2 Kbit = 256 字节，字地址 1 字节。器件地址字节：`1010 A2 A1 A0 R/W`。A2A1A0 由引脚接 GND 或 VCC 决定，全接地时写地址为 `0xA0`、读地址为 `0xA1`，最多 8 片挂同一总线。WP 脚接高电平会禁止写入（以器件手册为准）。

<figure class="fig">
<svg viewBox="0 0 760 158" class="dg" role="img" aria-label="图 2：AT24C02 的页写与随机读序列">
<text class="t" x="20" y="44" text-anchor="start">页写</text>
<rect class="b1" x="140" y="23" width="30" height="34"/>
<text class="ts" x="155" y="44" text-anchor="middle">S</text>
<rect class="b1" x="174" y="23" width="56" height="34"/>
<text class="ts" x="202" y="44" text-anchor="middle">0xA0</text>
<rect class="b2" x="234" y="23" width="24" height="34"/>
<text class="ts" x="246" y="44" text-anchor="middle">A</text>
<rect class="b1" x="262" y="23" width="50" height="34"/>
<text class="ts" x="287" y="44" text-anchor="middle">addr</text>
<rect class="b2" x="316" y="23" width="24" height="34"/>
<text class="ts" x="328" y="44" text-anchor="middle">A</text>
<rect class="b1" x="344" y="23" width="200" height="34"/>
<text class="ts" x="444" y="44" text-anchor="middle">data × 1～8，每字节后一个 A</text>
<rect class="b1" x="548" y="23" width="30" height="34"/>
<text class="ts" x="563" y="44" text-anchor="middle">P</text>
<text class="t" x="20" y="104" text-anchor="start">随机读</text>
<rect class="b1" x="140" y="83" width="30" height="34"/>
<text class="ts" x="155" y="104" text-anchor="middle">S</text>
<rect class="b1" x="174" y="83" width="56" height="34"/>
<text class="ts" x="202" y="104" text-anchor="middle">0xA0</text>
<rect class="b2" x="234" y="83" width="24" height="34"/>
<text class="ts" x="246" y="104" text-anchor="middle">A</text>
<rect class="b1" x="262" y="83" width="50" height="34"/>
<text class="ts" x="287" y="104" text-anchor="middle">addr</text>
<rect class="b2" x="316" y="83" width="24" height="34"/>
<text class="ts" x="328" y="104" text-anchor="middle">A</text>
<rect class="b1" x="344" y="83" width="30" height="34"/>
<text class="ts" x="359" y="104" text-anchor="middle">S</text>
<rect class="b1" x="378" y="83" width="56" height="34"/>
<text class="ts" x="406" y="104" text-anchor="middle">0xA1</text>
<rect class="b2" x="438" y="83" width="24" height="34"/>
<text class="ts" x="450" y="104" text-anchor="middle">A</text>
<rect class="b2" x="466" y="83" width="50" height="34"/>
<text class="ts" x="491" y="104" text-anchor="middle">data</text>
<rect class="b1" x="520" y="83" width="24" height="34"/>
<text class="ts" x="532" y="104" text-anchor="middle">N</text>
<rect class="b1" x="548" y="83" width="30" height="34"/>
<text class="ts" x="563" y="104" text-anchor="middle">P</text>
<text class="ts" x="380" y="146" text-anchor="middle">蓝：主机发送  绿：从机发送  A = ACK  N = NACK（主机读完了）</text>
</svg>
<figcaption>图 2：页写把 1～8 个字节一次送进去；读要先「假写」设置地址指针，再用重复起始（S）切成读</figcaption>
</figure>

- **字节写 / 页写**：S、0xA0、字地址，后面跟 1～8 个数据字节，P 之后才开始写周期；地址指针每字节自增。
- **随机读 / 顺序读**：先「假写」设置地址指针，再发重复 S 和 0xA1；每读一个字节主机发 ACK，从机继续送，最后一个字节发 NACK 再 STOP；读到 0xFF 后指针回到 0x00。

## 四、写周期与页边界

STOP 之后器件进入内部写周期，最长约 5 ms（以器件手册为准），期间对地址字节**不应答**。固定 `delay_ms(5)` 浪费时间，余量不足还会偶发丢数据；更好的是 **ACK 轮询**：反复发 `S + 0xA0`，一旦被应答就说明写完，立即继续。

<figure class="fig">
<svg viewBox="0 0 760 184" class="dg" role="img" aria-label="图 3：页写越过页边界会回绕覆盖">
<rect class="b4" x="100" y="80" width="66" height="38"/>
<text class="ts" x="133" y="103" text-anchor="middle">0x00 d2</text>
<rect class="b4" x="170" y="80" width="66" height="38"/>
<text class="ts" x="203" y="103" text-anchor="middle">0x01 d3</text>
<rect class="b4" x="240" y="80" width="66" height="38"/>
<text class="ts" x="273" y="103" text-anchor="middle">0x02 d4</text>
<rect class="b4" x="310" y="80" width="66" height="38"/>
<text class="ts" x="343" y="103" text-anchor="middle">0x03 d5</text>
<rect class="b" x="380" y="80" width="66" height="38"/>
<text class="ts" x="413" y="103" text-anchor="middle">0x04 旧</text>
<rect class="b" x="450" y="80" width="66" height="38"/>
<text class="ts" x="483" y="103" text-anchor="middle">0x05 旧</text>
<rect class="b3" x="520" y="80" width="66" height="38"/>
<text class="ts" x="553" y="103" text-anchor="middle">0x06 d0</text>
<rect class="b3" x="590" y="80" width="66" height="38"/>
<text class="ts" x="623" y="103" text-anchor="middle">0x07 d1</text>
<line class="la" x1="625" y1="76" x2="625" y2="52"/>
<line class="la" x1="625" y1="52" x2="133" y2="52"/>
<line class="la" x1="133" y1="52" x2="133" y2="76" marker-end="url(#arr-a)"/>
<text class="ta" x="380" y="70" text-anchor="middle">到页尾后回绕到页首，覆盖原有数据</text>
<text class="ts" x="380" y="176" text-anchor="middle">正确做法：先写 0x06～0x07 共 2 字节，等写周期结束，再从 0x08 起写剩下 4 字节</text>
</svg>
<figcaption>图 3：从 0x06 起连续写 6 字节 d0～d5，d2～d5 落回 0x00～0x03，覆盖页首原数据而不是进入下一页</figcaption>
</figure>

页写的指针只在页内自增：起始地址的低 3 位加上字节数超过 8 就会回绕。所以写入前要按 `n = 8 − (addr & 7)` 把数据切成不跨页的块，每块之间等写周期。

## 五、上拉、时钟延展与总线挂死

**上拉电阻**：SDA/SCL 都是开漏，必须外接上拉。下限由器件灌电流决定，上限由上升时间决定：

`Rmin = (Vdd − VOL) / IOL = (5 − 0.4) / 3 mA ≈ 1.53 kΩ`；`Rmax = tr / (0.8473 × Cb)`，标准模式 tr = 1000 ns 时，Cb = 100 pF 得 11.8 kΩ，Cb = 400 pF 得 2.95 kΩ。

短线、小电容时 4.7 kΩ 稳妥，线长或器件多时往小取。

**时钟延展**：从机来不及处理时会把 SCL 按低。主机释放 SCL 后必须读回它真的变高才继续（代码里的 `scl_high()`），否则会错位；AT24C02 一般不延展，别的器件可能会。

**总线挂死**：MCU 在从机发送中途复位，从机还以为在传数据，把 SDA 按低，之后的 START 发不出去。恢复办法见「深化」。

## 六、驱动代码（概念示意）

```c
#include <reg51.h>
#include <intrins.h>
typedef unsigned char u8;
typedef unsigned int  u16;
sbit SCL = P2^1;
sbit SDA = P2^0;                          // 两线都要外接上拉
#define I2C_DLY()  do { _nop_(); _nop_(); _nop_(); _nop_(); } while (0)   // 用示波器校准到 100 kHz 左右

static bit scl_high(void) {               // 释放 SCL，等从机放开（时钟延展）
    u16 t = 2000;
    SCL = 1;
    while (!SCL && --t) ;
    return SCL;                           // 超时返回 0
}
void i2c_start(void) { SDA = 1; scl_high(); I2C_DLY(); SDA = 0; I2C_DLY(); SCL = 0; }
void i2c_stop(void)  { SDA = 0; scl_high(); I2C_DLY(); SDA = 1; I2C_DLY(); }

bit i2c_send(u8 d) {                      // 返回 1 = 收到 ACK
    u8 i; bit ack;
    for (i = 0; i < 8; i++) {
        SDA = (d & 0x80) ? 1 : 0;         // MSB 先发，SCL 低时改 SDA
        d <<= 1;
        I2C_DLY(); scl_high(); I2C_DLY(); SCL = 0;
    }
    SDA = 1;                              // 释放 SDA 等应答
    I2C_DLY(); scl_high(); I2C_DLY();
    ack = !SDA;                           // 第 9 个时钟为高时采样，0 = ACK
    SCL = 0;
    return ack;
}
u8 i2c_recv(bit ack) {                    // ack = 1 继续读，0 = NACK（最后一字节）
    u8 i, d = 0;
    SDA = 1;                              // 释放 SDA，由从机驱动
    for (i = 0; i < 8; i++) {
        I2C_DLY(); scl_high();
        d <<= 1; if (SDA) d |= 1;
        I2C_DLY(); SCL = 0;
    }
    SDA = ack ? 0 : 1;
    I2C_DLY(); scl_high(); I2C_DLY(); SCL = 0;
    SDA = 1;
    return d;
}
```

在此之上实现 EEPROM 读写（`EE_W = 0xA0`、`EE_R = 0xA1`）：

```c
bit ee_ready(void) {                      // ACK 轮询：写周期内不应答
    u8 n = 200;
    while (n--) { i2c_start(); if (i2c_send(EE_W)) { i2c_stop(); return 1; } i2c_stop(); }
    return 0;
}
bit ee_write_page(u8 addr, const u8 *buf, u8 len) {   // 按页边界切块；len = 1 即字节写
    u8 n, i;
    while (len) {
        n = 8 - (addr & 7);  if (n > len) n = len;
        i2c_start();
        if (!i2c_send(EE_W) || !i2c_send(addr)) { i2c_stop(); return 0; }
        for (i = 0; i < n; i++) if (!i2c_send(*buf++)) { i2c_stop(); return 0; }
        i2c_stop();
        if (!ee_ready()) return 0;
        addr += n;  len -= n;
    }
    return 1;
}
void ee_read_buf(u8 addr, u8 *buf, u8 len) {          // 随机读 + 顺序读
    i2c_start(); i2c_send(EE_W); i2c_send(addr);      // 假写，设置地址指针
    i2c_start(); i2c_send(EE_R);                      // 重复起始，切到读
    while (len--) *buf++ = i2c_recv(len != 0);        // 最后一个发 NACK
    i2c_stop();
}
```

## 例子：用 EEPROM 记开机次数，轮流使用 64 个槽

AT24C02 擦写寿命约 100 万次（以器件手册为准）。固定写同一地址，上电 10 次/分钟（14400 次/天）时 `1e6 / 14400 ≈ 69` 天就到寿命。**磨损均衡**：每条记录 4 字节 `[cnt_hi, cnt_lo, ~cnt_hi, ~cnt_lo]`，256 / 4 = 64 个槽轮流写，寿命延长到约 `6.4e7 / 14400 ≈ 4444` 天（约 12 年）。记录对齐到 4 不会跨页；掉电写坏则取反校验不过，回退到上一条，最多丢一次计数；空白 EEPROM 全是 0xFF，`~0xFF = 0x00 ≠ 0xFF`，自然无效。

```c
u16 boot_count(void) {                    // 上电调用一次，返回第几次上电
    u8 s, b[4], idx = 0; u16 c, best = 0; bit found = 0;
    for (s = 0; s < 64; s++) {
        ee_read_buf(s * 4, b, 4);
        c = ((u16)b[0] << 8) | b[1];
        if (b[2] == (u8)~b[0] && b[3] == (u8)~b[1] && (!found || (int)(c - best) > 0)) {
            best = c; idx = s; found = 1;
        }
    }
    best++;
    idx = found ? (idx + 1) & 63 : 0;                 // 下一个槽
    b[0] = best >> 8; b[1] = best; b[2] = ~b[0]; b[3] = ~b[1];
    ee_write_page(idx * 4, b, 4);
    return best;
}
```

## 深化：挂死的总线怎么救

从机还在等剩下的位，SCL 脉冲会让它把数据送完并释放 SDA。所以恢复是**补时钟**：

```c
void i2c_recover(void) {                  // 开机或超时后调用
    u8 i;
    for (i = 0; i < 9 && !SDA; i++) { SCL = 0; I2C_DLY(); SCL = 1; I2C_DLY(); }
    i2c_stop();
}
```

最多 9 个脉冲（8 位数据加 1 位应答），最后发 STOP。示波器上 SDA 一直为低、SCL 没动作，多半就是挂死；开机与各类超时时都应调用它。

## 常见坑

1. 页写跨页，数据回绕覆盖页首，现象是前几个字节「消失」。
2. 写完不等写周期，下一次通信得到 NACK 或丢数据。
3. 没接上拉（P0 口也必须外接）。
4. 读最后一个字节忘记发 NACK，从机继续占着 SDA。
5. 忽略时钟延展，换会延展的器件后偶发错位。
6. 固定位置反复写 EEPROM，几个月就到寿命。

## 自测题

> [!QUESTION] AT24C02 的写地址和读地址分别是多少？
> A2A1A0 = 000 时，写 `0xA0`（1010 000 0），读 `0xA1`（1010 000 1）；最低位是 R/W。

> [!QUESTION] 从地址 0x06 一次页写 6 个字节会发生什么？
> 页大小 8 字节，0x06、0x07 写入后指针回绕到 0x00，后 4 个字节覆盖 0x00～0x03，页首原数据被破坏。应拆成两次写。

> [!QUESTION] 标准模式下 Cb = 400 pF 时，上拉电阻的上限是多少？
> Rmax = 1000 ns / (0.8473 × 400 pF) ≈ 2.95 kΩ，4.7 kΩ 就偏大了。

> [!QUESTION] 计数器用 64 个槽轮流写，寿命大约提高多少倍？
> 64 倍：每个槽只承担 1/64 的擦写，按 100 万次口径总共约 6400 万次上电。
