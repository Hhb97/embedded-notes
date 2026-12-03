---
level: 进阶
tags: [项目, ESP32, MQTT, Wi-Fi, 物联网, 低功耗]
summary: 用 ESP32 读温湿度、通过 Wi-Fi 以 MQTT 上报 JSON 并订阅命令主题控制继电器：覆盖主题设计、QoS、遗嘱、断线重连、TLS 与深度睡眠。
---

# 联网节点：ESP32 与 MQTT

> [!ABSTRACT] 一句话版本
> - MQTT 是「发布 / 订阅」模型：设备只和 broker 说话，主题（topic）就是地址，QoS 决定「丢了怎么办」。
> - 联网设备的难点不在第一次连上，而在**断了之后怎么恢复**：非阻塞重连、指数退避、遗嘱消息、看门狗缺一不可。
> - 密钥不进代码仓库；每台设备独立账号 + TLS，payload 先算字节再选 JSON 还是二进制。

## 一、系统结构与项目边界

目标：ESP32 每 60 秒读一次温湿度（SHT31，I2C），把 JSON 发布到 `site/lab1/node-01/telemetry`；同时订阅 `site/lab1/node-01/cmd/relay`，收到 `on` / `off` 就切换继电器；掉线时其他订阅者能立刻知道。

<figure class="fig">
<svg viewBox="0 0 760 220" class="dg" role="img" aria-label="图 1：传感器经 ESP32 与 Wi-Fi 到 broker，再分发给订阅者，命令沿相反方向回到继电器">
<rect class="b1" x="12" y="30" width="118" height="54" rx="9"/>
<rect class="b2" x="168" y="30" width="118" height="54" rx="9"/>
<rect class="b3" x="324" y="30" width="118" height="54" rx="9"/>
<rect class="b5" x="480" y="30" width="118" height="54" rx="9"/>
<rect class="b1" x="636" y="30" width="112" height="54" rx="9"/>
<line class="l" x1="130" y1="57" x2="168" y2="57" marker-end="url(#arr)"/>
<line class="l" x1="286" y1="57" x2="324" y2="57" marker-end="url(#arr)"/>
<line class="l" x1="442" y1="57" x2="480" y2="57" marker-end="url(#arr)"/>
<line class="l" x1="598" y1="57" x2="636" y2="57" marker-end="url(#arr)"/>
<text class="tb" x="71" y="48" text-anchor="middle" dominant-baseline="middle">SHT31</text>
<text class="ts" x="71" y="68" text-anchor="middle" dominant-baseline="middle">I2C 温湿度</text>
<text class="tb" x="227" y="48" text-anchor="middle" dominant-baseline="middle">ESP32</text>
<text class="ts" x="227" y="68" text-anchor="middle" dominant-baseline="middle">采样 + 组包</text>
<text class="tb" x="383" y="48" text-anchor="middle" dominant-baseline="middle">Wi-Fi / TCP</text>
<text class="ts" x="383" y="68" text-anchor="middle" dominant-baseline="middle">路由器 + TLS</text>
<text class="tb" x="539" y="48" text-anchor="middle" dominant-baseline="middle">Broker</text>
<text class="ts" x="539" y="68" text-anchor="middle" dominant-baseline="middle">Mosquitto</text>
<text class="tb" x="692" y="48" text-anchor="middle" dominant-baseline="middle">订阅者</text>
<text class="ts" x="692" y="68" text-anchor="middle" dominant-baseline="middle">看板 / 手机</text>
<text class="ts" x="250" y="104" text-anchor="middle" dominant-baseline="middle">publish telemetry</text>
<line class="ld" x1="692" y1="84" x2="692" y2="140"/>
<line class="ld" x1="692" y1="140" x2="227" y2="140" marker-end="url(#arr-a)"/>
<line class="ld" x1="227" y1="140" x2="227" y2="84" marker-end="url(#arr-a)"/>
<text class="ta" x="460" y="126" text-anchor="middle" dominant-baseline="middle">cmd/relay：on / off</text>
<rect class="b4" x="150" y="168" width="154" height="36" rx="8"/>
<text class="ts" x="227" y="186" text-anchor="middle" dominant-baseline="middle">继电器 / LED（GPIO）</text>
<rect class="bg" x="400" y="168" width="340" height="36" rx="7"/>
<text class="ts" x="570" y="186" text-anchor="middle" dominant-baseline="middle">status：online（retained），遗嘱：offline</text>
</svg>
<figcaption>图 1：系统结构。上行走 telemetry，下行走 cmd，在线状态走带遗嘱的 status 主题</figcaption>
</figure>

边界：不做 OTA 和配网界面（SSID 写在 `secrets.h`），先把「采样—联网—上报—命令—掉线可见」做稳。和 [温湿度监测节点](#/project/sensor-node) 的区别是：传输层从一根串口线变成了随时会断的网络连接。

## 二、MQTT 基础：broker、主题、QoS

**为什么不用裸 TCP / HTTP？** 裸 TCP 要自己定协议和重连；HTTP 头部冗长，设备想「被通知」只能轮询。MQTT 固定头 2 字节起，长连接，broker 负责转发与排队，适合小数据、弱网络。

推荐主题 `<site>/<area>/<device-id>/<类别>`：

```text
site/lab1/node-01/telemetry        设备 → 云：周期数据
site/lab1/node-01/status           设备 → 云：online/offline（retained）
site/lab1/node-01/cmd/relay        云 → 设备：命令
site/lab1/node-01/state/relay      设备 → 云：命令执行后的真实状态（retained）
```

规则：不以 `/` 开头，不放空格和中文；设备 ID 固定一层，订阅 `site/lab1/+/telemetry` 即可收全部节点（`+` 匹配一层，`#` 匹配其后所有层，只能在末尾）；发布主题**不能**含通配符；命令与遥测分开，ACL 才好写。

| QoS | 含义 | 报文交互 | 代价 / 用途 |
| --- | --- | --- | --- |
| 0 | 至多一次 | PUBLISH | 最省；周期遥测，丢一条无所谓 |
| 1 | 至少一次，可能重复 | PUBLISH → PUBACK | 多一个包；命令、告警，接收端要去重 |
| 2 | 恰好一次 | PUBLISH → PUBREC → PUBREL → PUBCOMP | 四次握手最慢；计费类场景 |

实际投递 QoS = min（发布 QoS，订阅 QoS）；QoS 只管「到 broker」和「到订阅者」两段，不保证业务已处理。

> [!WARNING] PubSubClient 的局限
> PubSubClient 只能以 QoS 0 **发布**，订阅可用 QoS 0 或 1。要 QoS 1/2 发布，请用 ESP-IDF 的 `esp_mqtt_client_publish(client, topic, data, len, qos, retain)` 等库；本页用 PubSubClient 只因它最易读。

<figure class="fig">
<svg viewBox="0 0 760 280" class="dg" role="img" aria-label="图 2：QoS 1 消息时序，发布方等到 PUBACK 才算完成，超时则带 DUP 标志重发">
<rect class="b1" x="70" y="12" width="120" height="30" rx="8"/>
<rect class="b3" x="320" y="12" width="120" height="30" rx="8"/>
<rect class="b2" x="570" y="12" width="120" height="30" rx="8"/>
<text class="tb" x="130" y="27" text-anchor="middle" dominant-baseline="middle">ESP32 发布者</text>
<text class="tb" x="380" y="27" text-anchor="middle" dominant-baseline="middle">Broker</text>
<text class="tb" x="630" y="27" text-anchor="middle" dominant-baseline="middle">订阅者</text>
<line class="ld" x1="130" y1="42" x2="130" y2="272"/>
<line class="ld" x1="380" y1="42" x2="380" y2="272"/>
<line class="ld" x1="630" y1="42" x2="630" y2="272"/>
<line class="la" x1="130" y1="70" x2="380" y2="82" marker-end="url(#arr-a)"/>
<text class="ts" x="250" y="60" text-anchor="middle">PUBLISH QoS1 id=7</text>
<line class="l" x1="380" y1="106" x2="130" y2="118" marker-end="url(#arr)"/>
<text class="ts" x="270" y="96" text-anchor="middle">PUBACK id=7（这次丢了）</text>
<line class="l" x1="380" y1="106" x2="630" y2="118" marker-end="url(#arr)"/>
<text class="ts" x="520" y="96" text-anchor="middle">PUBLISH 转发</text>
<line class="l" x1="630" y1="138" x2="380" y2="150" marker-end="url(#arr)"/>
<text class="ts" x="520" y="128" text-anchor="middle">PUBACK</text>
<rect class="b4" x="40" y="172" width="180" height="26" rx="7"/>
<text class="ts" x="130" y="185" text-anchor="middle" dominant-baseline="middle">超时未收到 PUBACK</text>
<line class="la" x1="130" y1="212" x2="380" y2="224" marker-end="url(#arr-a)"/>
<text class="ts" x="250" y="202" text-anchor="middle">PUBLISH DUP=1 id=7</text>
<line class="l" x1="380" y1="244" x2="130" y2="256" marker-end="url(#arr)"/>
<text class="ts" x="270" y="234" text-anchor="middle">PUBACK id=7</text>
<text class="ts" x="560" y="236" text-anchor="middle">订阅者可能收到两次</text>
</svg>
<figcaption>图 2：QoS 1 = 至少一次。ACK 丢了就重发，所以订阅者必须能容忍重复（用序号或幂等命令）</figcaption>
</figure>

- **Retained**：broker 保存该主题最后一条消息，新订阅者立刻收到。适合 `status`、`state` 这类「当前值」；清除方法是发一条**空负载**的 retained 消息。
- **遗嘱（LWT）**：CONNECT 时交给 broker，连接异常断开（没发 DISCONNECT）时由 broker 代发。惯用法：遗嘱 = retained 的 `offline`，连上后自己发 retained 的 `online`。
- **Keep-alive**：空闲时客户端发 PINGREQ；broker 约 1.5 × keep-alive 内没收到任何包就判定掉线并发遗嘱。60 s 最长约 90 s 发现，15 s 更灵敏但更耗电。
- **Clean session**（3.1.1）：`true` 断开即丢订阅和排队消息；`false` 保留订阅与 QoS 1/2 离线消息。遥测用 clean；要「离线期间的命令上线补收」才用持久会话（MQTT 5 为 Clean Start + Session Expiry）。

## 三、核心代码：连接、命令、周期上报

连接与回调（Arduino-ESP32 + PubSubClient，凭据全是占位符）：

```c
#include <WiFi.h>
#include <PubSubClient.h>
#include "secrets.h"          // WIFI_SSID / WIFI_PASS / MQTT_HOST / MQTT_USER / MQTT_PASS
static const int RELAY_PIN = 26;
WiFiClient net;               // TLS 时换成 WiFiClientSecure
PubSubClient mqtt(net);
const char *T_TELE = "site/lab1/node-01/telemetry";
const char *T_STAT = "site/lab1/node-01/status";
const char *T_CMD  = "site/lab1/node-01/cmd/relay";
const char *T_RSTA = "site/lab1/node-01/state/relay";

void onMessage(char *topic, byte *payload, unsigned int len) {
  char buf[16]; len = min(len, (unsigned)sizeof(buf) - 1);
  memcpy(buf, payload, len); buf[len] = 0;          // payload 不以 \0 结尾！
  if (!strcmp(buf, "on"))       digitalWrite(RELAY_PIN, HIGH);
  else if (!strcmp(buf, "off")) digitalWrite(RELAY_PIN, LOW);
  else return;                                       // 非法命令直接忽略
  mqtt.publish(T_RSTA, buf, true);                   // 回报真实状态，retained
}

bool mqttConnect() {
  // clientId, user, pass, willTopic, willQos, willRetain, willMsg, cleanSession
  bool ok = mqtt.connect("node-01", MQTT_USER, MQTT_PASS, T_STAT, 1, true, "offline", true);
  if (ok) { mqtt.publish(T_STAT, "online", true); mqtt.subscribe(T_CMD, 1); }
  return ok;
}
```

`setup()` 里：`pinMode(RELAY_PIN, OUTPUT)`、`mqtt.setServer(MQTT_HOST, 1883)`、`mqtt.setCallback(onMessage)`、`mqtt.setKeepAlive(60)`，再 `WiFi.mode(WIFI_STA); WiFi.begin(WIFI_SSID, WIFI_PASS);`——**别在这里 `while (WiFi.status() != WL_CONNECTED) delay(500);` 死等**，原因见下节。

周期上报用 `millis()` 做时间片，不用 `delay()`：

```c
#include <Adafruit_SHT31.h>
Adafruit_SHT31 sht;                       // setup() 里 sht.begin(0x44)
uint32_t lastPub = 0, seq = 0;

void publishTelemetry() {
  float t = sht.readTemperature(), h = sht.readHumidity();   // 失败返回 NaN
  if (isnan(t) || isnan(h)) return;                          // 不发假数据
  char msg[96];
  snprintf(msg, sizeof msg,
    "{\"t\":%.2f,\"h\":%.1f,\"ts\":%lu,\"rssi\":%d,\"seq\":%lu}",
    t, h, (unsigned long)time(nullptr), WiFi.RSSI(), (unsigned long)seq++);
  mqtt.publish(T_TELE, msg);              // PubSubClient：QoS 0
}
```

`loop()` 末尾：`if (mqtt.connected() && millis() - lastPub >= 60000) { lastPub = millis(); publishTelemetry(); }`。`time(nullptr)` 要先 `configTime(0, 0, "pool.ntp.org")` 对时，否则得到 1970 附近的秒数。

## 四、连接健壮性：重连、退避与不阻塞

路由器重启、broker 升级、信号弱都会断线。「能连上」只是 demo，「断了能自己回来」才是产品。三条原则：

1. **不阻塞主循环**：`loop()` 要持续 `mqtt.loop()`（处理 PING 与收包）、读传感器、响应按键；重连写成状态机，每次只推进一小步。
2. **指数退避 + 抖动**：1、2、4 s……封顶 60 s，再加随机几百毫秒，避免 broker 恢复时全体设备同时冲上来（惊群）。
3. **看门狗兜底**：状态机也可能卡死（库内部阻塞、TLS 异常）。每轮 `loop()` 走完才喂狗，长时间不在 `ONLINE` 就主动重启。

<figure class="fig">
<svg viewBox="0 0 760 260" class="dg" role="img" aria-label="图 3：联网状态机，Wi-Fi 连接、MQTT 连接、在线与退避四个状态之间的转换">
<rect class="b1" x="30" y="30" width="170" height="56" rx="10"/>
<rect class="b3" x="295" y="30" width="170" height="56" rx="10"/>
<rect class="b2" x="560" y="30" width="170" height="56" rx="10"/>
<rect class="b4" x="295" y="180" width="170" height="56" rx="10"/>
<text class="tb" x="115" y="50" text-anchor="middle" dominant-baseline="middle">WIFI_CONNECT</text>
<text class="ts" x="115" y="71" text-anchor="middle" dominant-baseline="middle">WiFi.begin 等联网</text>
<text class="tb" x="380" y="50" text-anchor="middle" dominant-baseline="middle">MQTT_CONNECT</text>
<text class="ts" x="380" y="71" text-anchor="middle" dominant-baseline="middle">connect + 订阅 + online</text>
<text class="tb" x="645" y="50" text-anchor="middle" dominant-baseline="middle">ONLINE</text>
<text class="ts" x="645" y="71" text-anchor="middle" dominant-baseline="middle">loop() + 周期上报</text>
<text class="tb" x="380" y="200" text-anchor="middle" dominant-baseline="middle">BACKOFF</text>
<text class="ts" x="380" y="221" text-anchor="middle" dominant-baseline="middle">等 1 → 2 → 4 … 60 s</text>
<line class="la" x1="200" y1="58" x2="295" y2="58" marker-end="url(#arr-a)"/>
<text class="ts" x="248" y="46" text-anchor="middle">已联网</text>
<line class="la" x1="465" y1="58" x2="560" y2="58" marker-end="url(#arr-a)"/>
<text class="ts" x="513" y="46" text-anchor="middle">CONNACK 0</text>
<line class="l" x1="380" y1="86" x2="380" y2="180" marker-end="url(#arr)"/>
<text class="ts" x="425" y="135" text-anchor="middle">失败 / 超时</text>
<line class="l" x1="295" y1="208" x2="115" y2="208"/>
<line class="l" x1="115" y1="208" x2="115" y2="86" marker-end="url(#arr)"/>
<text class="ts" x="205" y="196" text-anchor="middle">退避结束，重试</text>
<line class="l" x1="680" y1="86" x2="465" y2="194" marker-end="url(#arr)"/>
<text class="ts" x="625" y="150" text-anchor="middle">断线 / PING 超时</text>
<text class="ts" x="640" y="230" text-anchor="middle">成功后退避清零</text>
</svg>
<figcaption>图 3：联网状态机。失败一律进 BACKOFF，成功才把退避清零；任一状态卡太久由看门狗重启</figcaption>
</figure>

状态机的核心只有十几行：

```c
enum State { WIFI_CONNECT, MQTT_CONNECT, ONLINE, BACKOFF } st = WIFI_CONNECT;
uint32_t tState = 0, backoffMs = 1000;
void goBackoff() { backoffMs = min(backoffMs * 2, 60000u) + random(0, 500); st = BACKOFF; tState = millis(); }

void netStep() {
  switch (st) {
    case WIFI_CONNECT:
      if (WiFi.status() == WL_CONNECTED) st = MQTT_CONNECT;
      else if (millis() - tState > 15000) { WiFi.disconnect(); WiFi.begin(WIFI_SSID, WIFI_PASS); goBackoff(); }
      break;
    case MQTT_CONNECT:
      if (mqttConnect()) { backoffMs = 1000; st = ONLINE; } else goBackoff();
      break;
    case ONLINE:
      if (WiFi.status() != WL_CONNECTED) st = WIFI_CONNECT;
      else if (!mqtt.connected())        goBackoff();
      else                               mqtt.loop();
      break;
    case BACKOFF:
      if (millis() - tState >= backoffMs) { st = WIFI_CONNECT; tState = millis(); }
      break;
  }
}
```

> [!TIP] `mqtt.connect()` 本身会阻塞
> `connect()` 在 TCP / TLS 握手期间阻塞（可能数秒），看门狗超时要设得比最坏握手长，如 30 s；想完全非阻塞需异步库或独立 FreeRTOS 任务。`esp_task_wdt_init` 的参数在 Arduino-ESP32 2.x 与 3.x 不同，以所用版本文档为准。

## 五、Payload 设计：JSON 还是二进制

以 `{"t":25.62,"h":48.3,"ts":1767225600,"rssi":-61,"seq":1234}` 算账：

| 项目 | JSON | 紧凑二进制 |
| --- | --- | --- |
| payload | 58 字节 | 11 字节（温 2 + 湿 2 + 时间戳 4 + RSSI 1 + 序号 2） |
| 主题 `site/lab1/node-01/telemetry` | 27 字节 | 27 字节 |
| 固定头 + 主题长度 | 2 + 2 | 2 + 2 |
| 整个 MQTT 包 | **89 字节** | **42 字节** |
| 每天 1440 条 | 约 125 KB | 约 59 KB |

结论：Wi-Fi 下每天百 KB 级无所谓，**可调试性更值钱**，用 JSON；NB-IoT / LoRa 等按流量计费或帧很短的链路才做二进制，并带版本号。无论哪种：

- 带 UTC **时间戳**和**序号**，接收端靠序号去重、查丢包；没对上时就发 `ts: 0` 让服务端打到达时间，别发错的时间。
- 带 `rssi`、固件版本，便于区分「信号差还是程序错」。
- PubSubClient 默认缓冲区仅 256 字节（含主题与头），变长后要 `mqtt.setBufferSize(n)`，否则 `publish` 静默失败。

## 六、安全：TLS、账号与密钥

- **敏感数据不走 1883 明文**。TLS 端口通常 8883，用 `WiFiClientSecure`：`secure.setCACert(root_ca_pem);` 再传给 `PubSubClient`。`setInsecure()` 跳过校验，**只限本地调试**。
- TLS 要校验证书有效期，所以**先 NTP 对时再连 MQTT**，否则表现为「总连不上又没明显报错」。TLS 多占数十 KB 堆，以实测为准。
- **每台设备一个账号**，泄露一台只吊销一台。Mosquitto 用 `mosquitto_passwd` 建账号，ACL 如 `pattern readwrite site/lab1/%c/#`（`%c` 为 clientId，只能访问自己的子树）。
- **密钥不进仓库**：`secrets.h` 进 `.gitignore`，仓库只放全是占位符的 `secrets.example.h`；量产用 NVS（`Preferences`）等写入各设备独立凭据。
- 命令是**不可信输入**：限长、白名单（只认 `on` / `off`）、继电器命令不要 retained，否则每次重启都会重放旧命令。

## 七、省电：深度睡眠 + 周期醒来

电池节点改成「醒来—联网—发一条—睡」：

```c
RTC_DATA_ATTR uint32_t bootCount = 0;        // 存在 RTC 内存，深度睡眠后仍在（断电则丢）
void sleepFor(uint32_t sec) {
  mqtt.publish(T_STAT, "sleeping", true);    // 正常睡眠主动断开，避免触发遗嘱
  mqtt.disconnect();
  WiFi.disconnect(true);
  esp_sleep_enable_timer_wakeup((uint64_t)sec * 1000000ULL);
  esp_deep_sleep_start();                    // 唤醒后从 setup() 重新运行
}
```

深度睡眠等于复位，普通变量全丢，序号等要放进 `RTC_DATA_ATTR`；缩短联网时间可缓存 BSSID 与信道、用静态 IP 省 DHCP、攒几条一起发。预算方法见 [低功耗设计：从电流预算到睡眠策略](#/advanced/low-power)；开发板上的 USB 串口芯片和 LDO 会让睡眠电流远高于芯片手册值，别拿开发板读数估电池寿命。

## 例子：用 Mosquitto 做一次端到端验证

本机装好 Mosquitto，开两个终端（地址与账号均为示例）：

```bash
# 终端 A：订阅全部节点的遥测与状态（-v 显示主题）
mosquitto_sub -h 192.168.1.50 -u node-01 -P 'YOUR_PASSWORD' -v -t 'site/lab1/+/telemetry' -t 'site/lab1/+/status'
# 终端 B：下发命令，QoS 1，不要 retained
mosquitto_pub -h 192.168.1.50 -u node-01 -P 'YOUR_PASSWORD' -q 1 -t 'site/lab1/node-01/cmd/relay' -m 'on'
```

验收：

1. 上电后 A 先看到 `status online`，之后每 60 s 一条 JSON；
2. B 发 `on`，继电器吸合，A 收到 `state/relay` 为 `on`；
3. **拔掉 ESP32 电源**：约 1.5 × 60 = 90 s 内 A 收到遗嘱 `status offline`；
4. 重启路由器：串口应打印退避重试，恢复后自动回到 `online`；
5. 新开订阅者订阅 `site/lab1/+/status`，立刻收到各节点最后状态——retained 的作用。

公共测试 broker 仅供学习：明文、主题全网可见，别发真实数据，主题加随机前缀避免冲突。

## 深化：为什么「重复」比「丢失」更难处理

QoS 1 可能让命令到两次——幂等的 `on` / `off` 无妨，「翻转」或「+1」就会出错。命令优先用**绝对值**而不是**增量**；确需增量就带 `id`，设备记住最近几个已处理的 id。遥测同理：序号相同丢弃，序号跳变记丢包。**去重放在业务层**，别指望 QoS 2——设备重启后握手上下文同样会丢。

## 常见坑

1. 在 `setup()` 里死等联网，路由器一断设备就卡死
2. 重连无退避、无抖动，broker 一恢复就被设备群冲垮
3. 多台设备共用同一个 clientId，broker 只留一条连接，互相踢线反复重连
4. 回调里把 `payload` 当字符串用，没拷贝补 `\0`
5. 控制命令设成 retained，重启后重放旧命令
6. 缓冲区默认 256 字节，`publish` 返回 `false` 却没人检查
7. `setInsecure()` 或硬编码密码带进了量产固件 / 仓库
8. 没有 NTP 对时就开 TLS，证书「未生效」一直连不上

## 自测题

> [!QUESTION] QoS 0、1、2 的区别？温湿度遥测和继电器命令分别选哪个？
> QoS 0 至多一次，QoS 1 至少一次（PUBLISH + PUBACK，可能重复），QoS 2 恰好一次（四步握手）。周期遥测丢一条无所谓，用 QoS 0；继电器命令不能静默丢失，用 QoS 1 并让命令幂等（`on` / `off` 而非 toggle）。

> [!QUESTION] 设备拔电后别人怎么知道它掉线了？keep-alive 60 s 时最长多久发现？
> 靠遗嘱：CONNECT 时登记 retained 的 `offline`，连接异常断开时 broker 代发。broker 约 1.5 倍 keep-alive 没收到包才判定掉线，所以最长约 90 s；要更快就缩短 keep-alive，代价是更多 PING、更耗电。

> [!QUESTION] 为什么重连要指数退避并加随机抖动？给出一个序列。
> 避免故障恢复瞬间所有设备同时重连（惊群）和对故障 broker 高频冲击。序列如 1、2、4、8、16、32、60 s（封顶 60 s），每次加 0～500 ms 随机量，连上后清零。

> [!QUESTION] 同样的遥测，JSON 与二进制各占多少字节？何时换二进制？
> payload 58 B 对 11 B，加 27 B 主题和 4 B 头，整包 89 B 对 42 B；每天 1440 条约 125 KB 对 59 KB。Wi-Fi 下差别可忽略，优先 JSON；NB-IoT、LoRa 等按流量计费或帧很短的链路才换二进制，并带版本号。

> [!QUESTION] 为什么不能把 Wi-Fi 和 MQTT 密码写在源码里提交？怎么管理？
> 仓库或固件泄露就等于全部凭据泄露，共用密码还无法单台吊销。做法：`secrets.h` 进 `.gitignore`、仓库只放占位符示例；每台设备独立账号加 ACL；量产经 NVS 等写入各自凭据，并开启 TLS 与证书校验。
