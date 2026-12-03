---
level: 进阶
tags: [BLE, Wi-Fi, LoRa, ESP32, AT指令, 低功耗]
summary: 按距离、速率、功耗、成本与生态给 BLE、Wi-Fi、Zigbee、LoRa、NB-IoT 选型；讲清 AT 模组与 ESP32 SoC 两种接法、AT 握手重试，以及电池节点的功耗算账。
---

# 无线通信选型：蓝牙、Wi-Fi、LoRa 与 ESP32

> [!ABSTRACT] 一句话版本
> - 选无线先问四件事：传多远、传多少、电池撑多久、对端是谁（手机、路由器、网关还是基站）。
> - 接入方式两条路：MCU + AT 模组（协议栈在模组里），或 ESP32 这类 SoC（协议栈与你的程序同芯片）。
> - 电池节点的寿命由“睡眠电流 + 每次联网耗时 × 电流”决定，联网越快、越少，寿命越长；算账比选型号更重要。

## 一、先问四个问题，再看对比表

1. **距离**：房间内、整栋楼、几公里还是全国？
2. **数据量**：几个字节的读数，还是图片、音频、固件升级包？
3. **供电**：市电、可充电、还是一颗电池要用几年？
4. **对端是谁**：手机（BLE）、家里路由器（Wi-Fi）、自建网关（LoRa）、运营商基站（NB-IoT / Cat.1）。

下表数字是**典型量级，不是保证值**，实际取决于功率、天线、环境与具体芯片（以器件手册为准）：

| 技术 | 频段 | 典型距离 | 速率量级 | 功耗特点 | 拓扑 | 生态 / 成本 |
| --- | --- | --- | --- | --- | --- | --- |
| BLE | 2.4 GHz | 10～100 m | 约 1 Mbit/s 空中速率，应用层常为几十～几百 kbit/s | 广播 + 睡眠，平均 µA～百 µA | 星形，可 Mesh | 手机原生支持，芯片极便宜 |
| 经典蓝牙 | 2.4 GHz | ~10 m | 数 Mbit/s（EDR） | 较高 | 点对点 | 音频、串口透传（SPP） |
| Wi-Fi（2.4 GHz） | 2.4 GHz | 20～50 m 室内 | 数 Mbit/s～数十 Mbit/s | 发射数十～数百 mA | 星形（路由器） | 接入互联网最方便 |
| Zigbee / Thread | 2.4 GHz（802.15.4） | 10～100 m 每跳 | 250 kbit/s | 低，路由节点需常开 | Mesh | 智能家居（Thread 配合 Matter） |
| LoRa / LoRaWAN | 433 / 470～510 / 868 / 915 MHz 等 | 2～15 km（开阔） | 约 0.3～50 kbit/s | 极低，适合电池数年 | 星形（网关） | 要自建或租用网关 |
| NB-IoT | 运营商授权频段 | 基站覆盖，穿透强 | 几十 kbit/s | 有 PSM / eDRX 省电 | 星形（基站） | 需 SIM 与流量费 |
| 4G Cat.1 | 运营商授权频段 | 基站覆盖 | 上行可达数 Mbit/s | 峰值数百 mA | 星形（基站） | 模组贵于 NB-IoT，速率更高 |

## 二、决策树

<figure class="fig">
<svg viewBox="0 0 760 342" class="dg" role="img" aria-label="图 1：无线通信选型决策树">
<rect class="b5" x="280" y="20" width="200" height="40" rx="8"/>
<text class="ts" x="380.0" y="40.0" text-anchor="middle" dominant-baseline="middle">距离 ≤ 100 m ？</text>
<rect class="b5" x="70" y="120" width="230" height="44" rx="8"/>
<text class="ts" x="185.0" y="133.5" text-anchor="middle" dominant-baseline="middle">能接路由器 / 上云，</text>
<text class="ts" x="185.0" y="150.5" text-anchor="middle" dominant-baseline="middle">数据量大（OTA、图像）？</text>
<rect class="b5" x="470" y="120" width="230" height="44" rx="8"/>
<text class="ts" x="585.0" y="133.5" text-anchor="middle" dominant-baseline="middle">有蜂窝覆盖，</text>
<text class="ts" x="585.0" y="150.5" text-anchor="middle" dominant-baseline="middle">能接受流量费与较高功耗？</text>
<line class="l" x1="330" y1="60" x2="230" y2="120" marker-end="url(#arr)"/>
<text class="ta" x="260" y="84" text-anchor="middle" dominant-baseline="middle">是</text>
<line class="l" x1="430" y1="60" x2="540" y2="120" marker-end="url(#arr)"/>
<text class="ta" x="500" y="84" text-anchor="middle" dominant-baseline="middle">否</text>
<rect class="b2" x="20" y="230" width="160" height="50" rx="8"/>
<text class="ts" x="100.0" y="246.5" text-anchor="middle" dominant-baseline="middle">Wi-Fi</text>
<text class="ts" x="100.0" y="263.5" text-anchor="middle" dominant-baseline="middle">ESP32 / 模组</text>
<rect class="b1" x="210" y="230" width="190" height="50" rx="8"/>
<text class="ts" x="305.0" y="246.5" text-anchor="middle" dominant-baseline="middle">BLE（连手机、纽扣电池）</text>
<text class="ts" x="305.0" y="263.5" text-anchor="middle" dominant-baseline="middle">Zigbee / Thread（Mesh）</text>
<rect class="b3" x="430" y="230" width="150" height="50" rx="8"/>
<text class="ts" x="505.0" y="246.5" text-anchor="middle" dominant-baseline="middle">NB-IoT / Cat.1</text>
<text class="ts" x="505.0" y="263.5" text-anchor="middle" dominant-baseline="middle">广域、有运营商网</text>
<rect class="b4" x="600" y="230" width="140" height="50" rx="8"/>
<text class="ts" x="670.0" y="246.5" text-anchor="middle" dominant-baseline="middle">LoRa / LoRaWAN</text>
<text class="ts" x="670.0" y="263.5" text-anchor="middle" dominant-baseline="middle">自建网关、公里级</text>
<line class="l" x1="160" y1="164" x2="110" y2="230" marker-end="url(#arr)"/>
<text class="ta" x="120" y="196" text-anchor="middle" dominant-baseline="middle">是</text>
<line class="l" x1="210" y1="164" x2="290" y2="230" marker-end="url(#arr)"/>
<text class="ta" x="270" y="196" text-anchor="middle" dominant-baseline="middle">否</text>
<line class="l" x1="530" y1="164" x2="505" y2="230" marker-end="url(#arr)"/>
<text class="ta" x="500" y="196" text-anchor="middle" dominant-baseline="middle">是</text>
<line class="l" x1="640" y1="164" x2="670" y2="230" marker-end="url(#arr)"/>
<text class="ta" x="668" y="196" text-anchor="middle" dominant-baseline="middle">否</text>
<rect class="bg" x="20" y="304" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="316" text-anchor="middle" dominant-baseline="middle">先看距离与有无现成网络，再看功耗预算，最后才看价格与生态</text>
</svg>
<figcaption>图 1：无线选型决策树：距离、网络条件、数据量与功耗依次收窄范围</figcaption>
</figure>

经验结论：

- 要连手机、纽扣电池：**BLE**；要上云、传图或做 OTA：**Wi-Fi**；
- 公里级、小数据包（每次几个到几十字节）、电池多年：**LoRa**；
- 没法布网关、设备到处移动（车载、共享设备）：**NB-IoT / Cat.1**；
- 智能家居里几十个常供电节点要自组网：Zigbee / Thread。

没有“最好”的无线，只有“约束最匹配”的无线；同一个产品也常组合使用，例如 BLE 配网 + Wi-Fi 上云。

## 三、MCU 怎么接无线：AT 模组 vs SoC

<figure class="fig">
<svg viewBox="0 0 760 326" class="dg" role="img" aria-label="图 2：AT 模组方案与 ESP32 SoC 方案的系统结构对比">
<rect class="bg" x="20" y="40" width="350" height="230" rx="10"/>
<text class="tb" x="195" y="58" text-anchor="middle" dominant-baseline="middle">方案 A：MCU + AT 通信模组</text>
<rect class="b1" x="40" y="90" width="110" height="80" rx="8"/>
<text class="ts" x="95.0" y="121.5" text-anchor="middle" dominant-baseline="middle">STM32</text>
<text class="ts" x="95.0" y="138.5" text-anchor="middle" dominant-baseline="middle">业务逻辑</text>
<rect class="b2" x="220" y="90" width="130" height="80" rx="8"/>
<text class="ts" x="285.0" y="113.0" text-anchor="middle" dominant-baseline="middle">通信模组</text>
<text class="ts" x="285.0" y="130.0" text-anchor="middle" dominant-baseline="middle">射频 + 协议栈</text>
<text class="ts" x="285.0" y="147.0" text-anchor="middle" dominant-baseline="middle">固件已固化</text>
<line class="l" x1="150" y1="118" x2="220" y2="118" marker-end="url(#arr)"/>
<line class="l" x1="220" y1="142" x2="150" y2="142" marker-end="url(#arr)"/>
<text class="ts" x="185" y="108" text-anchor="middle" dominant-baseline="middle">UART</text>
<text class="ts" x="185" y="156" text-anchor="middle" dominant-baseline="middle">AT</text>
<line class="l" x1="285" y1="90" x2="285" y2="76"/>
<line class="l" x1="275" y1="76" x2="295" y2="76"/>
<text class="ts" x="302" y="78" text-anchor="start" dominant-baseline="middle">天线</text>
<text class="ts" x="195" y="200" text-anchor="middle" dominant-baseline="middle">MCU 只发 AT 指令、收 OK / 数据</text>
<text class="ts" x="195" y="220" text-anchor="middle" dominant-baseline="middle">换模组，业务代码基本不动</text>
<text class="ts" x="195" y="244" text-anchor="middle" dominant-baseline="middle">代价：多一颗芯片、多一层 AT 解析</text>
<rect class="bg" x="390" y="40" width="350" height="230" rx="10"/>
<text class="tb" x="565" y="58" text-anchor="middle" dominant-baseline="middle">方案 B：SoC（ESP32 自己跑协议栈）</text>
<rect class="b3" x="410" y="90" width="310" height="80" rx="8"/>
<text class="ts" x="565.0" y="121.5" text-anchor="middle" dominant-baseline="middle">ESP32：应用 + Wi-Fi / BLE 协议栈</text>
<text class="ts" x="565.0" y="138.5" text-anchor="middle" dominant-baseline="middle">FreeRTOS，双核，射频集成在片上</text>
<line class="l" x1="565" y1="90" x2="565" y2="76"/>
<line class="l" x1="555" y1="76" x2="575" y2="76"/>
<text class="ts" x="584" y="78" text-anchor="start" dominant-baseline="middle">天线</text>
<rect class="b" x="410" y="190" width="140" height="34" rx="8"/>
<text class="ts" x="480.0" y="207.0" text-anchor="middle" dominant-baseline="middle">I2C / SPI 传感器</text>
<rect class="b" x="580" y="190" width="140" height="34" rx="8"/>
<text class="ts" x="650.0" y="207.0" text-anchor="middle" dominant-baseline="middle">GPIO / ADC</text>
<line class="l" x1="480" y1="170" x2="480" y2="190"/>
<line class="l" x1="650" y1="170" x2="650" y2="190"/>
<text class="ts" x="565" y="246" text-anchor="middle" dominant-baseline="middle">应用与协议栈共享 CPU 与内存，省一颗 MCU</text>
<rect class="bg" x="20" y="288" width="720" height="24" rx="7"/>
<text class="ts" x="380" y="300" text-anchor="middle" dominant-baseline="middle">已有成熟 MCU 工程选 A；新项目、要 Wi-Fi / BLE 或要跑自己的联网逻辑选 B</text>
</svg>
<figcaption>图 2：两种接入方式：AT 模组把协议栈外包给模组，SoC 则让应用与协议栈跑在同一颗芯片上</figcaption>
</figure>

| | MCU + AT 模组 | ESP32 这类 SoC |
| --- | --- | --- |
| 协议栈在哪 | 模组内部，固件厂家提供 | 你的芯片上，用 SDK 调用 |
| 与 MCU 的接口 | UART（偶尔 SPI），发 AT 指令 | 直接在 MCU 里写代码 |
| 开发门槛 | 低：能发串口命令就行 | 稍高：要学 SDK 与 RTOS |
| 灵活度 | 受限于模组固件支持的指令 | 高：可自定义协议与低功耗策略 |
| 成本 | 多一颗 MCU | 通常更省 |
| 适用 | 已有成熟 STM32 / 51 工程要“加上联网” | 新项目、联网逻辑复杂 |

## 四、AT 指令握手：超时与重试

AT 模组用文本指令控制：发 `AT\r\n`，模组回 `OK\r\n`；出错回 `ERROR`；还会有**主动上报**（URC，如收到数据时的 `+IPD`）随时插进来。可靠的做法是“发送 → 等期望字符串 → 超时重试”，不同指令给不同超时：

```c
// rx_buf 由串口中断（或 DMA）填充；成功返回 1
int at_cmd(const char *cmd, const char *expect, uint32_t timeout_ms, int retries) {
    while (retries--) {
        rx_len = 0;  memset(rx_buf, 0, sizeof rx_buf);       // 清掉上次残留
        uart_write(cmd);  uart_write("\r\n");
        uint32_t t0 = HAL_GetTick();
        while (HAL_GetTick() - t0 < timeout_ms) {
            if (strstr((char *)rx_buf, expect))  return 1;
            if (strstr((char *)rx_buf, "ERROR")) break;      // 模块明确报错，不必干等
        }
    }
    return 0;
}
at_cmd("AT", "OK", 300, 10);                                 // 握手：上电后模块要数秒才就绪，多试几次
at_cmd("AT+CWJAP=\"demo_ap\",\"demo_pass\"", "WIFI GOT IP", 15000, 1);   // 连 Wi-Fi 给足 15 s（示例指令来自 Espressif AT 固件）
```

- **超时按指令类型分**：握手 100～500 ms；查询类 0.5～2 s；联网、网络注册、DNS 等数秒到数十秒；
- **重试有上限**：握手可以试 5～10 次，联网类通常 1～3 次，之后上报故障、重启模组，不要死循环；
- **关闭回显**（`ATE0`），否则你发出去的指令也会出现在接收缓冲里，被当作应答；
- 接收按行解析，别假设“发一条回一条”，URC 可能夹在中间。

## 五、为什么 ESP32 这么流行

乐鑫 ESP32 系列把 Wi-Fi 和 BLE 射频、MCU、存储接口集成在一颗芯片里。初代 ESP32 为双核 Xtensa LX6、最高 240 MHz、约 520 KB SRAM，支持 2.4 GHz Wi-Fi 和蓝牙（经典 + BLE）；后续有 S3（Wi-Fi + BLE 5）、C3（RISC-V 单核，低成本）、C6（加入 Wi-Fi 6 与 802.15.4）等型号，以官方选型表为准。流行的原因：价格低到可以直接当主 MCU 用；Wi-Fi 与 BLE 同片；官方 SDK ESP-IDF 基于 FreeRTOS（双核时可用 `xTaskCreatePinnedToCore()` 把任务绑到某个核）；Arduino、PlatformIO、MicroPython 都支持，社区资料极多。

| 开发路线 | 特点 | 适合 |
| --- | --- | --- |
| Arduino-ESP32 | `setup()` / `loop()`，库多，上手最快 | 原型验证、快速出样 |
| ESP-IDF | 官方框架，`idf.py build flash monitor`，可控制分区、OTA、功耗、任务 | 正式产品 |

常见坑：GPIO34～39 只能输入；使用 Wi-Fi 时 ADC2 不能用；GPIO0、2、12、15 等是**启动引脚**，上电电平会影响启动模式；Wi-Fi 发射瞬间电流可达数百 mA，供电不足会表现为随机 brownout 复位。

## 六、天线、射频布局与法规

- **天线长度**：四分之一波长 = c / (4f)。2.45 GHz 约 30.6 mm，868 MHz 约 86.4 mm（自由空间值，PCB 上因介质会略短）。所以 LoRa 的鞭状天线明显比 2.4 GHz 的长。
- **PCB 天线净空**：天线下方和周围不铺铜、不走线，放在板边，板边外不要有金属；射频走线按 50 Ω 阻抗控制，尽量短而直。
- **环境**：远离开关电源电感和大电流回路；金属外壳会严重衰减，需要外置天线或开窗；人手靠近也会让 2.4 GHz 失谐。
- **法规**：2.4 GHz 全球通用，但各国对发射功率有限制；Sub-GHz 频段各地区不同（例如 433、470～510、868、915 MHz），有些地区还有占空比限制；产品要做认证（CE、FCC、国内无线电型号核准等）。用预认证模组能大幅简化流程，具体以当地法规为准。

## 例子：一颗电池，LoRa 节点和 Wi-Fi 节点各能撑多久

平均电流 = Σ(电流 × 时间) ÷ 周期。两个节点都是每 10 分钟（600 s）上报一次，电池 2400 mAh、按 80 % 可用算 1920 mAh：

```text
LoRa 节点：睡眠 5 µA
  采集 8 mA × 0.15 s + 发射 40 mA × 0.4 s + 接收窗口 12 mA × 0.1 s = 18.4 mA·s = 5.11 µAh
  睡眠 5 µA × 599.35 s = 0.83 µAh
  合计 5.94 µAh / 600 s → 平均 35.7 µA → 1920 mAh / 35.7 µA ≈ 53800 h ≈ 6.1 年

Wi-Fi（ESP32 深度睡眠）：睡眠 10 µA
  醒来联网 + 发送 3 s，平均 120 mA = 360 mA·s = 100 µAh
  睡眠 10 µA × 597 s = 1.66 µAh
  合计 101.7 µAh / 600 s → 平均 610 µA → 1920 mAh / 0.61 mA ≈ 3150 h ≈ 131 天
```

差距约 17 倍，而且几乎全部来自“醒着的那 3 秒”。实际要再打折（电池自放电、低温容量下降、重发），6 年的结果常取一半估算。想让 Wi-Fi 节点寿命翻几倍，办法是缩短联网时间（固定 IP、保存路由器信道与 BSSID 以跳过扫描）和降低上报频率；深度睡眠的 ESP32 唤醒后从头运行，需要把状态存在 RTC 存储器或 Flash 里。进入深度睡眠示例：

```c
esp_sleep_enable_timer_wakeup(600ULL * 1000000ULL);   // 600 s 后定时唤醒（单位 µs）
esp_deep_sleep_start();                                // 之后从 app_main 重新开始运行
```

## 深化：LoRa 为什么能传那么远

两个因素叠加：频率低和接收灵敏度高。自由空间路径损耗 FSPL(dB) = 20·log₁₀(d / km) + 20·log₁₀(f / MHz) + 32.44：

```text
868 MHz，1 km：20·log10(1) + 20·log10(868) + 32.44 = 0 + 58.8 + 32.44 = 91.2 dB
868 MHz，5 km：13.98 + 58.8 + 32.44 = 105.2 dB
2.4 GHz，1 km：0 + 67.6 + 32.44 = 100.0 dB
```

发射 14 dBm（约 25 mW）时，5 km 处收到约 14 − 105 = −91 dBm。LoRa 在 SF12 / 125 kHz 下灵敏度可达约 −137 dBm（以所用芯片手册为准），还有 46 dB 余量可以吃掉建筑与树木的衰减；Wi-Fi 灵敏度只有约 −90 dBm，同样的 −91 dBm 已经收不到。代价是速率：LoRa 码元时间 Tsym = 2^SF / BW，BW = 125 kHz 时 SF7 为 1.02 ms、SF9 为 4.10 ms、SF12 为 32.8 ms，每升一档 SF，空中时间约翻倍、灵敏度约改善 2.5～3 dB，所以“远”就是“慢”和“占空比低”，不能用来传图像，也不适合需要实时响应的控制。

## 常见坑

1. AT 握手只试一次：模组上电后要数秒才就绪
2. 不关回显，自己发的指令被当成应答
3. 把 Wi-Fi 当“省电”方案用，忽略联网那几秒的电流
4. 天线下方铺地铜、放在金属外壳内，距离只剩标称值的零头
5. 供电 LDO 带不动 Wi-Fi 发射峰值，随机复位还以为是代码 bug
6. 没查所在地区的频段与功率规定就直接量产

## 自测题

> [!QUESTION] 一个装在田里的温湿度节点，每小时上报 20 字节，用 2 节 AA 电池，选哪种无线？为什么？
> LoRa（有现成网关时）或 NB-IoT。数据量极小、要工作数年，LoRa 平均电流可低至几十 µA；Wi-Fi 联网那几秒的电流太大，BLE 距离不够。

> [!QUESTION] 为什么 AT 指令要设超时并限制重试次数？
> 模块可能没上电、没注册网络或卡死；没有超时主程序会一直等，没有重试上限则会无限循环。应按指令类型设超时（握手几百 ms，联网数十秒），超过次数就上报并重启模组。

> [!QUESTION] 按上面的算法，某节点每 600 s 唤醒一次：睡眠 20 µA，工作 50 mA 持续 2 s，平均电流约多少？
> 工作电荷 50 mA × 2 s = 100 mA·s = 27.8 µAh；睡眠 20 µA × 598 s / 3600 = 3.32 µAh；合计 31.1 µAh / (600/3600 h) ≈ 187 µA。

> [!QUESTION] 为什么同样发射功率，868 MHz 的 LoRa 比 2.4 GHz 的 Wi-Fi 传得更远？
> 一是频率低，路径损耗小（1 km 处 91.2 dB 对 100.0 dB）；二是 LoRa 扩频后灵敏度可达约 −137 dBm，比 Wi-Fi 的约 −90 dBm 低 40 多 dB，换来的代价是速率只有几 kbit/s。
