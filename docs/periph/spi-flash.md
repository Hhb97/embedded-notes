---
level: 进阶
tags: [SPI, NOR Flash, W25Q, 磨损均衡, 日志存储]
summary: 以 W25Q 类 SPI NOR Flash 为例：命令集、先写使能后页编程再轮询 WIP 的正确顺序、C 驱动骨架，以及整扇区改写的风险与环形日志的寿命估算。
---

# SPI NOR Flash 驱动：命令、擦写与磨损均衡

> [!ABSTRACT] 一句话版本
> - NOR 擦除把位置 1、编程只能 1→0，所以「先擦后写」，擦除按扇区（4 KB）起步，编程每次最多一页（256 B）。
> - 每次擦写都是三步：WREN → 命令帧（CS 低 … CS 高）→ 轮询状态寄存器 WIP 直到 0；漏任何一步，现象都是「写了没生效」。
> - 磨损均衡的最简做法是追加式环形日志：写指针只往前走，每个扇区被擦的次数天然均匀，寿命用算式估即可。

本页接着 [Flash、EEPROM 与数据存储](#/periph/storage) 往下讲：那一页回答「参数怎么存才掉电安全」，这一页回答「外挂一颗 W25Q 之类的 SPI Flash，驱动到底怎么写」。总线本身（模式、CS）见 [I2C 与 SPI 总线](#/periph/i2c-spi)。

> [!NOTE] 以数据手册为准
> 下文用 Winbond W25Q 系列（如 W25Q64）的命令集举例，这是最常见的一套，很多厂家兼容。但**操作码、时序、擦除时间、状态寄存器位定义都必须对照所用器件的数据手册**，不同厂家、不同容量（尤其 >16 MB）会有差异。

## 一、NOR 的物理特性与命令集

NOR Flash 的存储单元擦除后全部读为 1（字节 0xFF）。编程只能把某些位从 1 改成 0，不能把 0 改回 1；想让 0 变回 1，只能把一整块区域擦除。所以**改写已有数据必须先擦后写**，而擦除的最小单位是扇区（常见 4 KB），不是字节。编程的最小单位虽然可以是 1 字节，但一条命令最多写一页（常见 256 B），且不能跨页。另外擦写次数有限，典型值约 10 万次/扇区（以手册为准）。

<figure class="fig">
<svg viewBox="0 0 760 262" class="dg" role="img" aria-label="图 1：W25Q64 的存储阵列分为芯片、块、扇区、页四级，擦除与编程粒度不同">
<text class="th" x="380" y="28" text-anchor="middle">四级粒度：擦除按扇区/块，编程按页</text>
<rect class="b1" x="30" y="52" width="150" height="56" rx="9"/>
<rect class="b2" x="220" y="52" width="150" height="56" rx="9"/>
<rect class="b3" x="410" y="52" width="150" height="56" rx="9"/>
<rect class="b5" x="600" y="52" width="130" height="56" rx="9"/>
<line class="l" x1="180" y1="80" x2="220" y2="80" marker-end="url(#arr)"/>
<line class="l" x1="370" y1="80" x2="410" y2="80" marker-end="url(#arr)"/>
<line class="l" x1="560" y1="80" x2="600" y2="80" marker-end="url(#arr)"/>
<text class="tb" x="105" y="70" text-anchor="middle" dominant-baseline="middle">整颗芯片</text>
<text class="ts" x="105" y="92" text-anchor="middle" dominant-baseline="middle">8 MB（64 Mbit）</text>
<text class="tb" x="295" y="70" text-anchor="middle" dominant-baseline="middle">Block 64 KB</text>
<text class="ts" x="295" y="92" text-anchor="middle" dominant-baseline="middle">共 128 个</text>
<text class="tb" x="485" y="70" text-anchor="middle" dominant-baseline="middle">Sector 4 KB</text>
<text class="ts" x="485" y="92" text-anchor="middle" dominant-baseline="middle">每 Block 16 个</text>
<text class="tb" x="665" y="70" text-anchor="middle" dominant-baseline="middle">Page 256 B</text>
<text class="ts" x="665" y="92" text-anchor="middle" dominant-baseline="middle">每 Sector 16 页</text>
<text class="ts" x="105" y="130" text-anchor="middle" dominant-baseline="middle">整片擦除 0xC7 / 0x60</text>
<text class="ts" x="105" y="148" text-anchor="middle" dominant-baseline="middle">典型数秒～数十秒</text>
<text class="ts" x="295" y="130" text-anchor="middle" dominant-baseline="middle">块擦除 0x52 / 0xD8</text>
<text class="ts" x="295" y="148" text-anchor="middle" dominant-baseline="middle">32 KB / 64 KB</text>
<text class="ts" x="485" y="130" text-anchor="middle" dominant-baseline="middle">扇区擦除 0x20</text>
<text class="ts" x="485" y="148" text-anchor="middle" dominant-baseline="middle">典型数十 ms</text>
<text class="ts" x="665" y="130" text-anchor="middle" dominant-baseline="middle">页编程 0x02</text>
<text class="ts" x="665" y="148" text-anchor="middle" dominant-baseline="middle">典型 0.4～3 ms</text>
<rect class="bg" x="20" y="176" width="720" height="68" rx="9"/>
<text class="ts" x="380" y="196" text-anchor="middle" dominant-baseline="middle">擦除：整个区域所有位变 1（0xFF）　　编程：只能把 1 改成 0，不能反向</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">所以改写 = 先擦（至少一个扇区）后写（最多一页一条命令）</text>
<text class="ts" x="380" y="234" text-anchor="middle" dominant-baseline="middle">耗时均为典型值，以所用器件数据手册为准</text>
</svg>
<figcaption>图 1：同一块 8 MB 阵列的四级粒度。擦除慢、粒度大；编程快、粒度小——驱动的复杂度几乎都来自这个不对称</figcaption>
</figure>

W25Q 风格常用命令如下（再次提醒：**以手册为准**）：

| 操作码 | 命令 | 地址/数据 | 说明 |
| --- | --- | --- | --- |
| 0x9F | Read JEDEC ID | 无地址，回 3 字节 | 厂商、存储类型、容量码；W25Q64 为 EF 40 17 |
| 0x06 | Write Enable (WREN) | 无 | 置位 WEL，任何擦写前必发 |
| 0x04 | Write Disable | 无 | 清 WEL |
| 0x05 | Read Status Register-1 | 回 1 字节 | bit0 = BUSY（常称 WIP），bit1 = WEL |
| 0x03 | Read Data | 24 位地址 | 慢速读，无 dummy，速率受手册限制 |
| 0x0B | Fast Read | 24 位地址 + 1 dummy | 更高时钟下使用 |
| 0x02 | Page Program | 24 位地址 + 1～256 B | 越过页尾会在本页内回卷 |
| 0x20 | Sector Erase 4 KB | 24 位地址 | 地址落在扇区内任意处即可 |
| 0x52 / 0xD8 | Block Erase 32 / 64 KB | 24 位地址 | 同上 |
| 0xC7 / 0x60 | Chip Erase | 无 | 整片擦除，耗时最长 |
| 0xB9 / 0xAB | Power-down / Release | 无 | 休眠与唤醒，休眠中只认唤醒命令 |

JEDEC ID 三个字节依次是厂商码（0xEF 为 Winbond）、存储类型（0x40）、容量码（0x17 表示 2^23 字节 = 8 MB）。**上电后第一件事就是读 ID**：读出 EF 40 17 说明接线、SPI 模式、CS 都对了；读出全 00 或全 FF，先查接线与供电，而不是驱动逻辑。

## 二、正确的写入顺序

SPI Flash 的命令以 **CS 下降沿开始、CS 上升沿结束**。擦除和编程命令是在 CS 拉高的那一刻才真正启动内部操作的，所以：一条命令的所有字节必须在同一次 CS 低电平内发完；命令发完忘了拉高 CS，什么都不会发生。接口方面，W25Q 一类器件通常支持 SPI 模式 0 和模式 3（以手册为准），时钟最高可达几十 MHz 以上，上限看手册和走线。

<figure class="fig">
<svg viewBox="0 0 760 310" class="dg" role="img" aria-label="图 2：先发 WREN，再发页编程帧，CS 拉高后器件内部编程，期间轮询 WIP 直到为 0">
<text class="th" x="380" y="26" text-anchor="middle">一次安全写入：WREN → 页编程 → 轮询 WIP</text>
<text class="ts" x="150" y="62" text-anchor="middle" dominant-baseline="middle">WREN 0x06</text>
<text class="ts" x="350" y="62" text-anchor="middle" dominant-baseline="middle">0x02 + A23~A0 + 数据 ≤ 256 B</text>
<text class="ts" x="652" y="62" text-anchor="middle" dominant-baseline="middle">读状态 0x05 × N</text>
<text class="ts" x="30" y="100" dominant-baseline="middle">CS#</text>
<line class="l" x1="70" y1="84" x2="120" y2="84"/>
<line class="l" x1="120" y1="84" x2="120" y2="116"/>
<line class="l" x1="120" y1="116" x2="180" y2="116"/>
<line class="l" x1="180" y1="116" x2="180" y2="84"/>
<line class="l" x1="180" y1="84" x2="230" y2="84"/>
<line class="l" x1="230" y1="84" x2="230" y2="116"/>
<line class="l" x1="230" y1="116" x2="470" y2="116"/>
<line class="l" x1="470" y1="116" x2="470" y2="84"/>
<line class="l" x1="470" y1="84" x2="570" y2="84"/>
<line class="l" x1="570" y1="84" x2="570" y2="116"/>
<line class="l" x1="570" y1="116" x2="605" y2="116"/>
<line class="l" x1="605" y1="116" x2="605" y2="84"/>
<line class="l" x1="605" y1="84" x2="635" y2="84"/>
<line class="l" x1="635" y1="84" x2="635" y2="116"/>
<line class="l" x1="635" y1="116" x2="670" y2="116"/>
<line class="l" x1="670" y1="116" x2="670" y2="84"/>
<line class="l" x1="670" y1="84" x2="700" y2="84"/>
<line class="l" x1="700" y1="84" x2="700" y2="116"/>
<line class="l" x1="700" y1="116" x2="735" y2="116"/>
<line class="l" x1="735" y1="116" x2="735" y2="84"/>
<line class="l" x1="735" y1="84" x2="750" y2="84"/>
<line class="ld" x1="470" y1="124" x2="470" y2="224"/>
<line class="ld" x1="700" y1="124" x2="700" y2="224"/>
<text class="ts" x="30" y="161" dominant-baseline="middle">WEL</text>
<rect class="b2" x="180" y="148" width="510" height="26" rx="6"/>
<text class="ts" x="435" y="161" text-anchor="middle" dominant-baseline="middle">WEL=1（WREN 后置位，编程完成自动清零）</text>
<text class="ts" x="30" y="203" dominant-baseline="middle">WIP</text>
<rect class="b3" x="470" y="190" width="220" height="26" rx="6"/>
<text class="ts" x="580" y="203" text-anchor="middle" dominant-baseline="middle">WIP=1 忙：内部编程 tPP</text>
<rect class="b1" x="690" y="190" width="50" height="26" rx="6"/>
<text class="ts" x="715" y="203" text-anchor="middle" dominant-baseline="middle">空闲</text>
<rect class="bg" x="20" y="238" width="720" height="60" rx="9"/>
<text class="ts" x="380" y="256" text-anchor="middle" dominant-baseline="middle">CS 上升沿才触发内部编程；WREN 与编程是两次独立的 CS 帧</text>
<text class="ts" x="380" y="280" text-anchor="middle" dominant-baseline="middle">每次编程/擦除之后都要等 WIP=0，再发下一条命令（手册允许的挂起类命令除外）</text>
</svg>
<figcaption>图 2：CS 波形与状态位对照。前两个轮询读到 WIP=1，第三次读到 0 才算完成</figcaption>
</figure>

典型耗时（均为典型值，见手册）：页编程约 0.4～3 ms，4 KB 扇区擦除数十到数百 ms，整片擦除数秒到数十秒。这个数量级决定了软件结构：**擦除不能在 1 ms 的中断里同步等**，要么放后台任务轮询，要么发起擦除后先去做别的事，过一会儿再查 WIP。

> [!WARNING] 擦除期间别想读这颗 Flash
> 擦写进行时（WIP=1），器件基本只响应读状态寄存器等少数命令；若固件或日志也放在这颗 Flash 上并用 XIP 执行，擦除时会卡死。是否支持擦除挂起（Suspend/Resume）以手册为准。

关于接口升级：器件还支持 Dual/Quad 读（如 0x3B、0x6B 一类命令），Quad 需先置位状态寄存器里的 QE 位（位置以手册为准）。STM32 里部分型号带 QUADSPI/OCTOSPI 外设，可把外部 Flash 映射成内存直接读。普通日志、参数存储用普通 SPI 就够了，不必一开始就上 QSPI。

## 三、C 驱动骨架

先把底层抽象成两个函数，驱动其余部分不依赖具体 MCU：

```c
extern void     spi_cs(int level);                 // 0 = 拉低选中, 1 = 拉高
extern void     spi_xfer(const uint8_t *tx, uint8_t *rx, uint32_t n); // 任一可为 NULL
extern uint32_t tick_ms(void);

#define CMD_WREN 0x06
#define CMD_RDSR1 0x05
#define CMD_RDID  0x9F
#define CMD_READ  0x03
#define CMD_PP    0x02
#define CMD_SE4K  0x20
#define SR_WIP    0x01

static void cmd_only(uint8_t c) { spi_cs(0); spi_xfer(&c, 0, 1); spi_cs(1); }

uint32_t flash_read_id(void) {            // 期望 W25Q64: 0xEF4017
    uint8_t tx[4] = {CMD_RDID, 0xFF, 0xFF, 0xFF}, rx[4];
    spi_cs(0); spi_xfer(tx, rx, 4); spi_cs(1);
    return ((uint32_t)rx[1] << 16) | (rx[2] << 8) | rx[3];
}

int flash_wait_busy(uint32_t timeout_ms) {   // 0 = 成功, -1 = 超时
    uint32_t t0 = tick_ms();
    uint8_t tx[2] = {CMD_RDSR1, 0xFF}, rx[2];
    do {
        spi_cs(0); spi_xfer(tx, rx, 2); spi_cs(1);
        if (!(rx[1] & SR_WIP)) return 0;
    } while ((uint32_t)(tick_ms() - t0) < timeout_ms);
    return -1;                               // 超时：别当成功继续往下写
}
```

页编程和任意长度写入。关键是 `flash_write` 要把请求按页边界切开，否则越过页尾的数据会回卷、覆盖本页开头：

```c
static void addr_hdr(uint8_t *h, uint8_t op, uint32_t a) {
    h[0] = op; h[1] = a >> 16; h[2] = a >> 8; h[3] = a;
}

static int flash_page_program(uint32_t addr, const uint8_t *p, uint32_t n) {
    uint8_t h[4];                            // 调用者保证 n <= 256 且不跨页
    addr_hdr(h, CMD_PP, addr);
    cmd_only(CMD_WREN);                      // 帧 1：写使能
    spi_cs(0); spi_xfer(h, 0, 4); spi_xfer(p, 0, n); spi_cs(1);  // 帧 2
    return flash_wait_busy(10);              // 超时值按手册 max 留余量
}

int flash_write(uint32_t addr, const uint8_t *p, uint32_t len) {
    while (len) {                            // 目标区域必须事先已擦除
        uint32_t room = 256 - (addr & 0xFF); // 本页还剩多少字节
        uint32_t n = len < room ? len : room;
        if (flash_page_program(addr, p, n)) return -1;
        addr += n; p += n; len -= n;
    }
    return 0;
}

int flash_erase_sector(uint32_t addr) {
    uint8_t h[4]; addr_hdr(h, CMD_SE4K, addr);
    cmd_only(CMD_WREN);
    spi_cs(0); spi_xfer(h, 0, 4); spi_cs(1);
    return flash_wait_busy(500);             // 擦除最大值以手册为准，常在数百 ms
}
```

读取更简单：`CMD_READ` + 24 位地址后连续读，CS 不拉高就地址自增，可一口气读任意长度。超过 16 MB（128 Mbit）的器件需要 4 字节地址模式，以手册为准。

> [!TIP] 先把读 ID 跑通
> 联调顺序：读 ID → 读一块全新片子应全 0xFF → 擦一个扇区 → 写 16 字节 → 读回比较。哪步失败，就在哪步查，不要一上来就写日志逻辑。

## 四、整扇区「读—改—擦—写」为什么危险

只想改一个字节时，朴素做法是：把所在 4 KB 扇区读进 RAM → 在 RAM 里改 → 擦扇区 → 整扇区写回。它有两个问题：

1. **要 4 KB 的 RAM**。很多小型 MCU 的 RAM 还不够这个数，栈上开个 4 KB 数组就溢出。
2. **擦除之后、写回之前掉电，这个扇区里所有数据永久丢失**——包括与你要改的那一个字节毫无关系的邻居数据。上电后读到的是一片 0xFF，或者只写回了一半。

数字上看，擦 4 KB 约几十毫秒，写回 16 页约 16 × 0.4～3 ms，掉电窗口少说几十到上百毫秒；电池设备拔电池、电源跌落，都有这个概率。

| 方案 | 掉电安全 | RAM 需求 | 磨损 | 适用 |
| --- | --- | --- | --- | --- |
| 原地读改擦写 | 差，窗口内全丢 | 4 KB | 同一扇区被反复擦 | 仅一次性烧录数据 |
| 双扇区交替 + 序号 + CRC | 好 | 一条记录大小 | 两个扇区轮流 | 少量配置参数 |
| 追加式日志 / 环形 | 好 | 一条记录大小 | 均匀 | 日志、事件、计数 |
| LittleFS 等文件系统 | 好（写时复制） | 数百字节～KB | 动态均衡 | 需要文件、目录时 |

结论：**别把 SPI Flash 当 EEPROM 用**。要么让数据以「追加一条新记录」的形式更新，要么让数据天然按扇区组织（一个扇区就是一个整体，要改就整个换到另一扇区）。

## 五、磨损均衡与日志式存储

典型寿命约 10 万次擦除/扇区（典型值，见手册）。动态磨损均衡只在「经常被改写的数据」之间轮换物理位置；静态磨损均衡还会定期把长期不动的冷数据搬走，让整颗芯片的每个扇区一起老化。日志类应用不需要这么复杂：**追加式环形日志本身就均匀**。

<figure class="fig">
<svg viewBox="0 0 760 276" class="dg" role="img" aria-label="图 3：环形日志中写指针依次推进，每个扇区被擦除的次数相同，下方为一条 32 字节记录的布局">
<text class="th" x="380" y="26" text-anchor="middle">环形日志：写指针只往前走，擦除总在写指针前面</text>
<rect class="b2" x="40" y="46" width="80" height="52" rx="8"/>
<rect class="b2" x="128" y="46" width="80" height="52" rx="8"/>
<rect class="b2" x="216" y="46" width="80" height="52" rx="8"/>
<rect class="b3" x="304" y="46" width="80" height="52" rx="8"/>
<rect class="b4" x="392" y="46" width="80" height="52" rx="8"/>
<rect class="b" x="480" y="46" width="80" height="52" rx="8"/>
<rect class="b" x="568" y="46" width="80" height="52" rx="8"/>
<rect class="b" x="656" y="46" width="80" height="52" rx="8"/>
<text class="tb" x="80" y="64" text-anchor="middle" dominant-baseline="middle">S0</text>
<text class="ts" x="80" y="84" text-anchor="middle" dominant-baseline="middle">有效</text>
<text class="tb" x="168" y="64" text-anchor="middle" dominant-baseline="middle">S1</text>
<text class="ts" x="168" y="84" text-anchor="middle" dominant-baseline="middle">有效</text>
<text class="tb" x="256" y="64" text-anchor="middle" dominant-baseline="middle">S2</text>
<text class="ts" x="256" y="84" text-anchor="middle" dominant-baseline="middle">有效</text>
<text class="tb" x="344" y="64" text-anchor="middle" dominant-baseline="middle">S3</text>
<text class="ts" x="344" y="84" text-anchor="middle" dominant-baseline="middle">写指针</text>
<text class="tb" x="432" y="64" text-anchor="middle" dominant-baseline="middle">S4</text>
<text class="ts" x="432" y="84" text-anchor="middle" dominant-baseline="middle">下一个：先擦</text>
<text class="tb" x="520" y="64" text-anchor="middle" dominant-baseline="middle">S5</text>
<text class="ts" x="520" y="84" text-anchor="middle" dominant-baseline="middle">最旧</text>
<text class="tb" x="608" y="64" text-anchor="middle" dominant-baseline="middle">S6</text>
<text class="ts" x="608" y="84" text-anchor="middle" dominant-baseline="middle">较旧</text>
<text class="tb" x="696" y="64" text-anchor="middle" dominant-baseline="middle">S7</text>
<text class="ts" x="696" y="84" text-anchor="middle" dominant-baseline="middle">较旧</text>
<line class="ld" x1="696" y1="102" x2="696" y2="122"/>
<line class="ld" x1="696" y1="122" x2="80" y2="122"/>
<line class="ld" x1="80" y1="122" x2="80" y2="102" marker-end="url(#arr)"/>
<text class="ts" x="380" y="140" text-anchor="middle" dominant-baseline="middle">S7 之后回到 S0（图中只画 8 个，8 MB 的片子共 2048 个扇区）</text>
<text class="ts" x="380" y="170" text-anchor="middle" dominant-baseline="middle">一条记录 = 32 B：8 条/页，128 条/扇区</text>
<rect class="b1" x="60" y="184" width="80" height="40" rx="0"/>
<rect class="b1" x="140" y="184" width="70" height="40" rx="0"/>
<rect class="b3" x="210" y="184" width="100" height="40" rx="0"/>
<rect class="b2" x="310" y="184" width="300" height="40" rx="0"/>
<rect class="b4" x="610" y="184" width="90" height="40" rx="0"/>
<text class="ts" x="100" y="204" text-anchor="middle" dominant-baseline="middle">magic 1 B</text>
<text class="ts" x="175" y="204" text-anchor="middle" dominant-baseline="middle">len 1 B</text>
<text class="ts" x="260" y="204" text-anchor="middle" dominant-baseline="middle">seq 4 B</text>
<text class="ts" x="460" y="204" text-anchor="middle" dominant-baseline="middle">数据 24 B</text>
<text class="ts" x="655" y="204" text-anchor="middle" dominant-baseline="middle">CRC16 2 B</text>
<text class="ts" x="380" y="248" text-anchor="middle" dominant-baseline="middle">上电扫描：找到第一个全 0xFF 的槽即写指针；CRC 错的槽视为坏记录，跳过、不复用</text>
</svg>
<figcaption>图 3：环形日志与记录布局。seq 单调递增，上电后最大 seq 的有效记录就是「最新」</figcaption>
</figure>

追加规则很短：写满当前扇区的最后一条后，**在写第一条新记录之前**先擦下一个扇区（或提前预擦一个）；每条记录自带 seq 与 CRC，掉电留下的半条记录 CRC 对不上，上电时跳过，而且那个槽位已不是 0xFF，不能再编程，只能留着等整扇区擦除。

在此基础上做一个极小的键值存储（KV）就是：记录里多一个 key，同一个 key 取 seq 最大且 CRC 正确的那条；扇区快满时把每个 key 的最新值搬到新扇区，再擦旧扇区（垃圾回收）。如果需求再复杂（目录、多文件、大小不固定），别自己造，用现成的：**LittleFS**（专为 NOR Flash 设计，写时复制、动态磨损均衡、掉电安全）或 **FatFS**（兼容 PC，但本身不做磨损均衡、掉电安全要自己兜底）。

> [!IMPORTANT] 写保护位
> 状态寄存器里的 BP0～BP2（以及 SRP 等位）会把一部分地址或整片设为写保护，被保护区域的擦写会被默默忽略，WREN 也照发、WIP 也不置位。「怎么写都没反应」时先读状态寄存器；位的确切含义与保护区域映射以手册为准。

## 例子：每秒记 32 字节，8 MB 的片子能撑多久

条件：每秒追加 1 条 32 字节记录，使用整颗 8 MB（W25Q64）做环形日志，擦写寿命按 10 万次/扇区（典型值）计。

```text
每页记录数    = 256 / 32           = 8 条（正好整除，记录不会跨页）
每扇区记录数  = 4096 / 32          = 128 条
扇区擦除间隔  = 128 条 × 1 s       = 128 s 擦一次
扇区总数      = 8 MB / 4 KB = 8 388 608 / 4096 = 2048 个
环转一圈时间  = 2048 × 128 s       = 262 144 s ≈ 3.03 天
每个扇区每圈擦 1 次，寿命 = 100 000 圈 × 262 144 s
              = 2.62144 × 10^10 s ÷ 31 536 000 s/年 ≈ 831 年
```

对比：如果只用 1 个扇区反复擦写，同样每 128 s 擦一次，寿命 = 100 000 × 128 s = 1.28 × 10^7 s ≈ 148 天。环形日志把寿命拉长了 2048 倍。

| 记录周期 | 一圈时间 | 理论寿命（10 万次） |
| --- | --- | --- |
| 1 s | 约 3.03 天 | 约 831 年 |
| 100 ms | 约 7.3 小时 | 约 83 年 |
| 10 ms | 约 44 分钟 | 约 8.3 年 |
| 1 ms | 约 4.4 分钟 | 约 10 个月 |

观察三点：一是寿命与周期成正比，高频记录要重新核算；二是「一圈时间」也是日志保留时长，1 s 周期只保留约 3 天，要保留一个月就得换更大的片子或降低记录频率；三是这里只算了擦除寿命，数据保持时间（典型 20 年量级）与高温下的衰减以手册为准。

## 深化：擦除是异步的，别让它堵住采样

扇区擦除要几十到几百 ms，而 1 s 一条的日志其实压力不大——真正的坑是**擦除期间采样与写入在同一个任务里同步等待**。更稳的结构是：采样入 RAM 环形队列，另有后台任务消费队列、写 Flash；轮到擦下一个扇区时，队列里多积压几条，擦完再一起写。队列深度按「最坏擦除时间 ÷ 采样周期 + 余量」估：500 ms ÷ 10 ms = 50 条，再留一倍余量取 100 条，每条 32 B 只占 3.2 KB。这也和 [环形缓冲区与生产者-消费者](#/rtos/ringbuffer) 是同一思路。

另外，工作电流需要关注：编程、擦除时电流比读时大得多（具体 mA 值以手册为准），电池供电的场景下，擦写瞬间的压降可能让 MCU 复位；不用时可发 0xB9 进入 Power-down，用 0xAB 唤醒。

## 常见坑

1. 忘记 WREN：命令发了，WEL 没置位，擦写被静默忽略，读回来还是旧数据。
2. 命令帧发完没拉高 CS，或者把 WREN 和 0x02 放在同一次 CS 低电平里。
3. 编程前没擦除：1→0 之外的修改无法完成，读回来是「新旧数据按位与」的结果。
4. 一次写超过 256 B 或越过页尾：多出的数据回卷，覆盖本页开头，而不是写到下一页。
5. 不等 WIP 就发下一条命令，或者 `flash_wait_busy` 没有超时，器件异常时整个系统卡死。
6. 把整扇区读改擦写当常规操作，掉电窗口内数据全丢；同一个扇区被反复擦，几个月就写穿。
7. 被 BP/SRP 保护的区域擦写「无反应」，却一直当驱动 bug 查。
8. 不同厂家的 ID、状态位、命令不完全一样，换料后没有重新对手册。

## 自测题

> [!QUESTION] 为什么 NOR Flash 写已有数据前必须擦除？
> 编程只能把位从 1 改成 0，不能改回 1；要让 0 变回 1 只能擦除，且擦除的最小单位是扇区（常见 4 KB）。不擦就写，得到的是新旧数据按位与的结果。

> [!QUESTION] 向页内偏移 0xF0 处用 0x02 命令一次写 32 字节会发生什么？该怎么处理？
> 本页只剩 256 − 240 = 16 字节，前 16 字节正常写到页尾，后 16 字节回卷到本页开头 0x00 起，覆盖本页已有内容。应拆成 16 + 16 字节两次页编程，第二次的起始地址是下一页的开头。

> [!QUESTION] 读 JEDEC ID 得到 EF 40 17，分别代表什么？
> EF 是厂商码（Winbond），40 是存储类型，17 是容量码，对应 2^23 = 8 MB（W25Q64）。读到全 00 或全 FF 要先查供电、接线、SPI 模式与 CS。

> [!QUESTION] 每秒写一条 32 字节记录，使用 8 MB 环形日志，扇区擦写寿命按 10 万次，理论寿命大约多少？
> 每扇区 128 条，2048 个扇区，一圈 128 × 2048 = 262 144 s ≈ 3.03 天；10 万圈约 2.62 × 10^10 s ≈ 831 年。若只用一个扇区则只有约 148 天。

> [!QUESTION] 「读—改—擦—写」整扇区为什么不推荐？
> 要 4 KB RAM；擦除后写回前掉电会丢整个扇区（含无关数据）；同一扇区被反复擦，磨损集中。改用追加式日志、双扇区交替加 CRC，或 LittleFS。

> [!QUESTION] 为什么写完数据后要轮询 WIP，而不是读一下数据就算完成？
> CS 拉高后器件才在内部慢慢编程或擦除，期间 WIP=1，此时发新的擦写命令会被忽略，读也不可靠。必须等 WIP 变 0（带超时），才能确认这次操作完成。
