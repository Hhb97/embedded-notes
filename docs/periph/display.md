---
level: 基础
tags: [显示, LCD1602, OLED, SSD1306, TFT, RGB565, 帧缓冲]
summary: 三类常用显示器件的接口、初始化与带宽账：LCD1602 的时序、OLED 的页寻址与帧缓冲、TFT 的 RGB565 与 SPI+DMA 刷新，附选型对比与字库开销。
---

# 显示器件：LCD1602、OLED 与 TFT

> [!ABSTRACT] 一句话版本
> - LCD1602 是「字符屏」：字库在控制器里，你只写地址和字符码；OLED 与 TFT 是「点阵屏」：每个像素都归你管。
> - 点阵屏的通用套路是「RAM 里画好，再整体推给屏」，代价是内存和总线带宽，两者都能算出来。
> - 选型先问：要不要彩色、MCU 有多少 RAM、总线能跑多快，而不是「哪个好看」。

## 一、字符屏 LCD1602（HD44780 类控制器）

16 列 × 2 行，字模在控制器的 CGROM 里，写进去的是字符码（ASCII 通用）。常见 16 脚：VSS、VDD、V0（对比度，接电位器）、RS、RW、E、D0~D7、背光 A/K（A 端需限流电阻，以模块手册为准）。

| 信号 | 含义 |
| --- | --- |
| RS | 0 = 命令 / 读忙标志；1 = 数据 |
| RW | 0 = 写；1 = 读（只写时常直接接地省一个 IO） |
| E | 使能，**下降沿锁存**，高电平期间数据线必须稳定 |

<figure class="fig">
<svg viewBox="0 0 760 340" class="dg" role="img" aria-label="图 1：LCD1602 写一个字节的时序，E 下降沿锁存数据">
<text class="th" x="380" y="22" text-anchor="middle">写数据周期（RS=1，RW=0）</text>
<text class="t" x="120" y="75" text-anchor="end" dominant-baseline="middle">RS</text>
<text class="t" x="120" y="135" text-anchor="end" dominant-baseline="middle">RW</text>
<text class="t" x="120" y="195" text-anchor="end" dominant-baseline="middle">E</text>
<text class="t" x="120" y="255" text-anchor="end" dominant-baseline="middle">D4~D7</text>
<line class="ld" x1="260" y1="44" x2="260" y2="285"/>
<line class="ld" x1="420" y1="44" x2="420" y2="285"/>
<line class="l" x1="150" y1="90" x2="170" y2="90"/>
<line class="l" x1="170" y1="90" x2="170" y2="60"/>
<line class="l" x1="170" y1="60" x2="450" y2="60"/>
<line class="l" x1="450" y1="60" x2="450" y2="90"/>
<line class="l" x1="450" y1="90" x2="720" y2="90"/>
<line class="l" x1="150" y1="150" x2="720" y2="150"/>
<line class="l" x1="150" y1="210" x2="260" y2="210"/>
<line class="l" x1="260" y1="210" x2="260" y2="180"/>
<line class="l" x1="260" y1="180" x2="420" y2="180"/>
<line class="l" x1="420" y1="180" x2="420" y2="210"/>
<line class="l" x1="420" y1="210" x2="720" y2="210"/>
<line class="l" x1="150" y1="255" x2="220" y2="255"/>
<line class="l" x1="220" y1="255" x2="232" y2="240"/>
<line class="l" x1="220" y1="255" x2="232" y2="270"/>
<line class="l" x1="232" y1="240" x2="460" y2="240"/>
<line class="l" x1="232" y1="270" x2="460" y2="270"/>
<line class="l" x1="460" y1="240" x2="472" y2="255"/>
<line class="l" x1="460" y1="270" x2="472" y2="255"/>
<line class="l" x1="472" y1="255" x2="720" y2="255"/>
<text class="ts" x="346" y="255" text-anchor="middle" dominant-baseline="middle">数据有效</text>
<text class="ta" x="420" y="296" text-anchor="middle" dominant-baseline="middle">锁存点</text>
<line class="la" x1="170" y1="304" x2="258" y2="304" marker-end="url(#arr-a)"/>
<text class="ts" x="214" y="318" text-anchor="middle" dominant-baseline="middle">tAS</text>
<line class="la" x1="262" y1="304" x2="418" y2="304" marker-end="url(#arr-a)"/>
<text class="ts" x="340" y="318" text-anchor="middle" dominant-baseline="middle">PWEH 脉宽</text>
<line class="la" x1="422" y1="304" x2="472" y2="304" marker-end="url(#arr-a)"/>
<text class="ts" x="447" y="318" text-anchor="middle" dominant-baseline="middle">tH</text>
<text class="ts" x="620" y="304" text-anchor="middle" dominant-baseline="middle">典型 tAS≥40 · PWEH≥230 · tH≥10 ns</text>
<text class="ts" x="620" y="320" text-anchor="middle" dominant-baseline="middle">以模块手册为准</text>
</svg>
<figcaption>图 1：LCD1602 写一个字节的时序，RS/RW 先建立，E 拉高后数据稳定，E 下降沿锁存</figcaption>
</figure>

**4 位与 8 位**：8 位用 D0~D7，一字节一次 E 脉冲；4 位只接 D4~D7，**高 4 位先发、低 4 位后发**，一字节两次 E 脉冲。屏本身就慢，4 位省 4 个 IO 且无感，STM32 项目几乎都用 4 位。

**初始化**：必须按手册的软复位流程（上电等 >40 ms → 发 0x30 三次，间隔 >4.1 ms 与 >100 µs → 切 4 位 → 功能设置 → 关显示 → 清屏 → 输入模式 → 开显示）。常用命令：0x28 功能设置（4 位、2 行、5×8）、0x0C 开显示无光标、0x06 地址自增、0x01 清屏（约 1.52 ms，最慢）、`0x80|地址` 设 DDRAM（约 37 µs）。忙标志（RS=0、RW=1 读，D7=1 为忙）可轮询；教学项目更省事的做法是按最坏时间延时。

```c
static void lcd_nibble(uint8_t n) {      // lcd_pin_*() 是自己的引脚封装
    lcd_pin_d(n & 0x0F);
    lcd_pin_e(1); delay_us(2);           // E 高 > 230 ns
    lcd_pin_e(0); delay_us(50);          // 下降沿锁存，等命令执行
}
static void lcd_write(uint8_t rs, uint8_t v) {
    lcd_pin_rs(rs);
    lcd_nibble(v >> 4); lcd_nibble(v & 0x0F);   // 高半字节先发
}
void lcd_init(void) {
    HAL_Delay(50);                       // 上电 > 40 ms
    lcd_pin_rs(0);
    lcd_nibble(0x03); HAL_Delay(5);      // 0x30，等 > 4.1 ms
    lcd_nibble(0x03); delay_us(150);
    lcd_nibble(0x03); delay_us(150);
    lcd_nibble(0x02);                    // 切到 4 位
    lcd_write(0, 0x28); lcd_write(0, 0x08);
    lcd_write(0, 0x01); HAL_Delay(2);    // 清屏 > 1.52 ms
    lcd_write(0, 0x06); lcd_write(0, 0x0C);
}
```

**DDRAM 地址不连续**：第 1 行 0x00~0x0F 可见，第 2 行从 0x40 开始（0x40~0x4F）。定位第 r 行第 c 列发 `0x80 | (r ? 0x40 : 0) | c`；写超过 16 列的字符会进入看不见的地址，不会自动换行。**自定义字符**：CGRAM 存 8 个（字符码 0~7），先发 `0x40 | (码<<3)` 再写 8 字节（每字节低 5 位一行），之后写字符码 0~7 即可显示，电池图标、℃ 都靠它。

## 二、OLED（SSD1306）：页寻址与帧缓冲

0.96 寸 128×64 单色 OLED 最常见，主控 SSD1306，像素自发光、无背光、对比度高，但**长时间静态显示会烧屏**。接口二选一：**I2C**（4 脚，7 位地址常为 0x3C，每次传输以控制字节开头：0x00=命令，0x40=显示数据）或 **SPI**（多 DC、RES、CS，速度快一个数量级）。

GDDRAM 是 128×64 bit = **1024 字节**，分 8 **页**，每页 128 列，**一个字节 = 同一列里竖直的 8 个像素**，bit0 在上、bit7 在下。

<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：SSD1306 的 8 页 × 128 列内存布局，一个字节是一列中竖直的 8 个像素">
<text class="th" x="260" y="22" text-anchor="middle">GDDRAM：128 列 × 8 页 = 1024 字节</text>
<rect class="b" x="80" y="40" width="360" height="224" rx="3"/>
<rect class="b3" x="80" y="96" width="360" height="28" rx="3"/>
<line class="l" x1="80" y1="68" x2="440" y2="68"/>
<line class="l" x1="80" y1="152" x2="440" y2="152"/>
<line class="l" x1="80" y1="180" x2="440" y2="180"/>
<line class="l" x1="80" y1="208" x2="440" y2="208"/>
<line class="l" x1="80" y1="236" x2="440" y2="236"/>
<text class="ts" x="72" y="54" text-anchor="end" dominant-baseline="middle">Page 0</text>
<text class="ts" x="72" y="82" text-anchor="end" dominant-baseline="middle">Page 1</text>
<text class="ts" x="72" y="110" text-anchor="end" dominant-baseline="middle">Page 2</text>
<text class="ts" x="72" y="166" text-anchor="end" dominant-baseline="middle">⋮</text>
<text class="ts" x="72" y="250" text-anchor="end" dominant-baseline="middle">Page 7</text>
<text class="ts" x="80" y="280" text-anchor="start" dominant-baseline="middle">col 0</text>
<text class="ts" x="440" y="280" text-anchor="end" dominant-baseline="middle">col 127</text>
<text class="ts" x="260" y="280" text-anchor="middle" dominant-baseline="middle">列方向 →</text>
<circle class="bf" cx="183" cy="108" r="4"/>
<line class="la" x1="187" y1="108" x2="500" y2="108" marker-end="url(#arr-a)"/>
<text class="ta" x="300" y="92" text-anchor="middle" dominant-baseline="middle">像素 (40, 19)</text>
<rect class="b1" x="520" y="50" width="70" height="128" rx="2"/>
<rect class="b4" x="520" y="98" width="70" height="16" rx="2"/>
<text class="ts" x="555" y="58" text-anchor="middle" dominant-baseline="middle">bit0 上</text>
<text class="ts" x="555" y="106" text-anchor="middle" dominant-baseline="middle">bit3 = 1</text>
<text class="ts" x="555" y="170" text-anchor="middle" dominant-baseline="middle">bit7 下</text>
<text class="t" x="620" y="76" text-anchor="start" dominant-baseline="middle">第 296 字节</text>
<rect class="bg" x="520" y="196" width="220" height="68" rx="7"/>
<text class="tm" x="630" y="214" text-anchor="middle" dominant-baseline="middle">page = y &gt;&gt; 3</text>
<text class="tm" x="630" y="232" text-anchor="middle" dominant-baseline="middle">bit  = y &amp; 7</text>
<text class="tm" x="630" y="250" text-anchor="middle" dominant-baseline="middle">idx  = page*128 + x</text>
<rect class="bg" x="20" y="298" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="310" text-anchor="middle" dominant-baseline="middle">横着写一个字节会点亮竖直 8 个点：画横线容易，画竖线与字符要做位运算</text>
</svg>
<figcaption>图 2：SSD1306 的页 / 列布局，一个字节对应屏幕上一列竖直的 8 个像素</figcaption>
</figure>

**为什么要 RAM 帧缓冲再整体刷新？** 直接改屏内 GDDRAM 要先读字节、改一位、再写回（SPI 模式通常读不了），一次 I2C 来回就是几百 µs。更好的办法：MCU 留 1 KB 数组 `fb[]`，所有绘图只改这块 RAM（纯 CPU 运算，快），画完一帧一口气发给屏。收益是**没有闪烁**，也便于局部更新、反色、叠加，代价是 1 KB RAM。

```c
#define OLED_ADDR (0x3C << 1)            // HAL 要 8 位地址
static uint8_t fb[128 * 8];              // 1024 字节帧缓冲

static void oled_cmd(uint8_t c) {
    HAL_I2C_Mem_Write(&hi2c1, OLED_ADDR, 0x00, I2C_MEMADD_SIZE_8BIT, &c, 1, 20);
}
void oled_init(void) {                   // 命令值来自 SSD1306 手册
    static const uint8_t seq[] = {
        0xAE, 0x20, 0x00,                // 关显示；水平寻址
        0xA8, 0x3F, 0xD3, 0x00,          // 64 路复用；偏移 0
        0xA1, 0xC8, 0xDA, 0x12,          // 段/COM 方向与引脚配置
        0x81, 0x7F, 0x8D, 0x14, 0xAF     // 对比度；开电荷泵；开显示
    };
    for (uint8_t i = 0; i < sizeof seq; i++) oled_cmd(seq[i]);
}
void oled_pixel(uint8_t x, uint8_t y, uint8_t on) {
    if (x >= 128 || y >= 64) return;     // 越界检查，别写穿数组
    uint16_t idx = (y >> 3) * 128 + x;
    if (on) fb[idx] |=  (1u << (y & 7));
    else    fb[idx] &= ~(1u << (y & 7));
}
void oled_flush(void) {                  // 水平寻址：一次连发 1024 字节
    oled_cmd(0x21); oled_cmd(0); oled_cmd(127);   // 列 0~127
    oled_cmd(0x22); oled_cmd(0); oled_cmd(7);     // 页 0~7
    HAL_I2C_Mem_Write(&hi2c1, OLED_ADDR, 0x40, I2C_MEMADD_SIZE_8BIT, fb, 1024, 100);
}
```

部分 1.3 寸模块是 SH1106（列有 2 列偏移），照搬上面代码会右移 2 像素，先确认主控型号。

## 三、彩色 TFT 与 RGB565

2.0~3.2 寸 SPI 小彩屏常见 ILI9341（240×320）、ST7789（240×240 / 240×320），命令集大体遵循 MIPI DCS：`0x2A` 设列范围、`0x2B` 设行范围、`0x2C` 开始写显存，之后连续灌像素，控制器在窗口内自动换行。SPI 多一根 DC（命令 / 数据）。

每像素 16 位：R5、G6、B5（人眼对绿最敏感）：

```c
static inline uint16_t rgb565(uint8_t r, uint8_t g, uint8_t b) {
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3);
}
// 红 0xF800，绿 0x07E0，蓝 0x001F；橙 (255,128,0) → 0xF800|0x0400 = 0xFC00
```

SPI **高字节先发**而 Cortex-M 是小端，直接把 `uint16_t` 数组当字节发会红蓝错位，要在发送前交换字节。

整屏 240×320 共 153 600 字节，放不进 STM32F103C8 的 20 KB RAM，所以 TFT 通常**不做整屏帧缓冲**，而是：

- **局部刷新**：只推变化的矩形窗口；
- **分块缓冲 + DMA**：开 8~16 KB 缓冲，画一块发一块；`HAL_SPI_Transmit_DMA()` 的长度参数是 16 位，**单次最多 65 535 字节**，大块要拆；在 `HAL_SPI_TxCpltCallback()` 里切换双缓冲；
- 要整屏帧缓冲就用带 SDRAM / LTDC 的芯片（部分 F4/F7/H7）。

## 四、对比与选型

| 项目 | LCD1602 | OLED 12864 | SPI TFT 2.0~3.2 寸 |
| --- | --- | --- | --- |
| 分辨率 | 16×2 字符 | 128×64 单色 | 240×320 彩色 |
| 功耗 | 背光十几 mA，关背光极低 | 全亮约 20 mA 量级，黑底省电 | 背光 30~100 mA 以上 |
| 成本 | 最低 | 低 | 中 |
| 接口 | 并行 6~10 IO | I2C 或 SPI | SPI + DC/RES |
| RAM 需求 | 0 | 1 KB | 几~十几 KB 分块 |
| 阳光下可读 | 反射式可读 | 偏暗 | 较差 |

功耗为量级参考，以所用模块手册为准。

<figure class="fig">
<svg viewBox="0 0 760 270" class="dg" role="img" aria-label="图 3：显示器件选型决策图，先看是否要彩色，再看是否要图形与中文">
<text class="th" x="380" y="22" text-anchor="middle">选型从需求出发，不从“好看”出发</text>
<rect class="b5" x="280" y="40" width="200" height="44" rx="9"/>
<text class="t" x="380" y="62" text-anchor="middle" dominant-baseline="middle">需要彩色或图片？</text>
<rect class="b3" x="30" y="130" width="200" height="44" rx="9"/>
<text class="t" x="130" y="152" text-anchor="middle" dominant-baseline="middle">SPI TFT + DMA 分块</text>
<rect class="b5" x="320" y="130" width="200" height="44" rx="9"/>
<text class="t" x="420" y="152" text-anchor="middle" dominant-baseline="middle">要图形 / 中文 / 曲线？</text>
<rect class="b2" x="270" y="206" width="170" height="44" rx="9"/>
<text class="t" x="355" y="228" text-anchor="middle" dominant-baseline="middle">OLED 12864</text>
<rect class="b1" x="480" y="206" width="170" height="44" rx="9"/>
<text class="t" x="565" y="228" text-anchor="middle" dominant-baseline="middle">LCD1602 字符屏</text>
<line class="l" x1="330" y1="84" x2="180" y2="130" marker-end="url(#arr)"/>
<line class="l" x1="430" y1="84" x2="450" y2="130" marker-end="url(#arr)"/>
<line class="l" x1="390" y1="174" x2="355" y2="206" marker-end="url(#arr)"/>
<line class="l" x1="470" y1="174" x2="540" y2="206" marker-end="url(#arr)"/>
<text class="ts" x="230" y="100" text-anchor="middle" dominant-baseline="middle">是</text>
<text class="ts" x="455" y="104" text-anchor="middle" dominant-baseline="middle">否</text>
<text class="ts" x="360" y="192" text-anchor="middle" dominant-baseline="middle">是</text>
<text class="ts" x="525" y="192" text-anchor="middle" dominant-baseline="middle">否</text>
<rect class="bg" x="600" y="56" width="140" height="110" rx="7"/>
<text class="ts" x="670" y="76" text-anchor="middle" dominant-baseline="middle">再用四个约束校验</text>
<text class="ts" x="670" y="98" text-anchor="middle" dominant-baseline="middle">RAM 够不够</text>
<text class="ts" x="670" y="118" text-anchor="middle" dominant-baseline="middle">总线速度</text>
<text class="ts" x="670" y="138" text-anchor="middle" dominant-baseline="middle">阳光下可读</text>
<text class="ts" x="670" y="156" text-anchor="middle" dominant-baseline="middle">功耗预算</text>
</svg>
<figcaption>图 3：显示器件选型决策图，沿着「要不要彩色 → 要不要图形」走，再用右侧四个约束校验</figcaption>
</figure>

## 五、字库、刷新策略与撕裂

字库占用：5×7 ASCII 每字符 5 字节，95 个共 475 B；8×16 ASCII 每字符 16 字节，共 1 520 B；16×16 汉字每字 32 字节，GB2312 一级 3 755 字约 117 KB；24×24 每字 72 字节，约 264 KB。放不进小 Flash 时只收录界面用到的几十个字，或外挂 SPI Flash 字库（见 [Flash、EEPROM 与数据存储](#/periph/storage)）。

- **闪烁**：先清屏再逐个重画，中间状态被人眼看到。对策：在 RAM 里画完整帧再推；LCD1602 不要每轮发 0x01（耗 1.52 ms 且整屏消隐），直接覆盖或补空格。
- **撕裂**：屏正在扫描时改了显存，上半截旧帧、下半截新帧。带 TE 引脚的 TFT 可在垂直消隐期开始推送；SSD1306 画面小、速度快，通常可忽略。
- **刷新节奏**：用 tick 差判断（见 [裸机架构与状态机](#/rtos/baremetal)），只在内容变化时刷新，数字显示 5~10 帧/秒足够；脏区域做法见 [OLED 菜单与人机交互](#/project/oled-menu)。

## 例子：算一算 OLED 与 TFT 的刷新账

**OLED，I2C 400 kHz**：每字节 8 位数据 + 1 位应答 = 9 个时钟，1 024×9 = 9 216 个时钟，`9 216 / 400 000 ≈ 23 ms`，加地址与命令约 0.2 ms，整屏约 **23~24 ms**（上限约 42 帧/秒）；100 kHz 则约 **92 ms**，菜单滚动明显拖手。SPI 8 MHz：`8 192 / 8e6 ≈ 1 ms`。

**TFT 整屏**：76 800 像素 × 16 bit = 1 228 800 bit。SPI 36 MHz（STM32F103 的 SPI1 最高 72/2）：`1 228 800 / 36e6 ≈ 34 ms`，约 29 帧/秒；18 MHz 则约 68 ms、14.6 帧/秒。实际能跑多高以模块实测为准，线长影响很大。

**TFT 局部**：6 位数字（每位 16×32 像素）：`6×16×32×16 = 49 152 bit`，36 MHz 下 ≈ 1.4 ms，一块 6 KB 缓冲即可，比整屏快约 24 倍。**结论：数值更新用局部窗口，整屏刷新只在换页时做。**

## 深化：为什么 DMA 不一定让帧率翻倍

DMA 让 CPU 空出来，但**总线时间不变**：34 ms 的传输 DMA 一毫秒也省不掉。它的收益是并行——传输同时 CPU 渲染下一块，帧时间变成 `max(渲染, 传输)` 而不是两者之和。若渲染只要 5 ms，用 DMA 后帧时间从 39 ms 降到约 34 ms，只快 13%；真想提速只能提高 SPI 时钟、缩小刷新面积，或改并行（FSMC / 8080）接口。另一个常见误区：DMA 发送未完成时修改缓冲，屏上会出现条状花屏，发完回调之后再复用。

## 常见坑

1. LCD1602 全是黑块或白块：V0 对比度没调、初始化延时太短、4 位模式没先发 0x03 三次。
2. 每个循环都发 0x01 清屏，闪烁严重，主循环还被拖慢 1.5 ms。
3. OLED 把 7 位地址 0x3C 直接传给 HAL，应传 `0x3C << 1`，否则 `HAL_I2C_Mem_Write` 返回 `HAL_ERROR`，画面全黑。
4. 画像素不做越界检查，`fb[]` 被写穿。
5. RGB565 字节序没换，红变蓝；忘了设 0x3A 像素格式，颜色错乱。
6. 以为 DMA 能一次发完 153 600 字节：HAL 长度是 16 位，会被截断。

## 自测题

> [!QUESTION] LCD1602 第 2 行第 5 列（从 0 计）应发什么命令设置光标？
> 第 2 行 DDRAM 起始 0x40，加列号 5 得 0x45，设地址命令最高位置 1：`0x80 | 0x45 = 0xC5`。

> [!QUESTION] 128×64 单色 OLED 帧缓冲要多少字节？像素 (40, 19) 对应哪个字节的哪一位？
> 128×64/8 = 1024 字节。page = 19>>3 = 2，bit = 19&7 = 3，下标 = 2×128+40 = 296，即 `fb[296] |= 1<<3`。

> [!QUESTION] 240×320 的 RGB565 屏，SPI 18 MHz，整屏刷新最少多久？20 KB RAM 的单片机能做整屏帧缓冲吗？
> 1 228 800 bit ÷ 18 MHz ≈ 68 ms（约 14.6 帧/秒）。整屏帧缓冲要 153 600 字节，远超 20 KB，只能分块或局部刷新。

> [!QUESTION] 为什么 OLED 用 I2C 400 kHz 整屏刷新不会低于 20 ms？
> 1 024 字节每字节 9 个时钟（含应答），共 9 216 个时钟，400 kHz 下约 23 ms；想更快只能换 SPI 或缩小刷新区域。

> [!QUESTION] 用 16×16 点阵显示 500 个不同汉字，字库至少多大？
> 每字 16×16/8 = 32 字节，500 字 = 16 000 字节，约 15.6 KB。
