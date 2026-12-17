// 嵌入式开发笔记目录：按学习阶段排序，翻页（上一篇 / 下一篇）就是推荐的阅读顺序
// ① 入门准备 → ② 51 单片机 → ③ STM32 基础 → ④ 外设与接口 → ⑤ 工具与调试 → ⑥ 裸机与 RTOS → ⑦ 项目实战 → ⑧ 深入与可靠性
// 每个阶段先「看懂电路」再「写程序」：电路类笔记（路径仍在 circuit/ 下）按它服务的阶段插进对应分类
window.NAV = [
  {
    id: 'start', title: '① 入门准备', desc: '学习路线、C 语言与硬件的关系，以及读懂电路图所需的最少元件知识',
    children: [
      {
        title: '先搞清方向', children: [
          { title: '学习路线与工具链', path: 'start/roadmap' },
          { title: 'C 语言与硬件基础', path: 'start/c-hardware' },
          { title: '嵌入式 C 语言必会：位操作、volatile、指针与结构体', path: 'start/c-embedded' }
        ]
      },
      {
        title: '读懂电路', children: [
          { title: '常用元件与电路读图', path: 'circuit/basics' },
          { title: 'LED 与按键：两个最常用电路', path: 'circuit/led-button' },
          { title: '电源与稳压：LDO、DC-DC 与去耦', path: 'circuit/power' }
        ]
      }
    ]
  },
  {
    id: 'c51', title: '② 51 单片机', desc: '用最经典的 8051 讲清时序、寄存器、中断与外设驱动，建立可迁移的底层直觉',
    children: [
      {
        title: '最小系统：电路与时序', children: [
          { title: '51 最小系统电路图', path: 'circuit/min-system-51' },
          { title: '51 最小系统与时序', path: 'c51/min-system' },
          { title: 'GPIO：LED 与按键', path: 'c51/gpio' }
        ]
      },
      {
        title: '核心外设', children: [
          { title: '定时器与中断', path: 'c51/timer-irq' },
          { title: '串口通信', path: 'c51/uart' },
          { title: '数码管、矩阵键盘与总线', path: 'c51/display-bus' },
          { title: 'DS18B20 与单总线时序', path: 'c51/onewire' },
          { title: '软件模拟 I2C 与 AT24C02', path: 'c51/i2c-eeprom' },
          { title: '红外遥控与 NEC 协议解码', path: 'c51/ir-nec' }
        ]
      }
    ]
  },
  {
    id: 'stm32', title: '③ STM32 基础', desc: '从最小系统与时钟树出发，理解 HAL 库封装了什么，掌握中断与 DMA 两条主线',
    children: [
      {
        title: '芯片与最小系统', children: [
          { title: 'STM32 最小系统与下载电路', path: 'circuit/stm32-min' },
          { title: 'STM32 选型与时钟树', path: 'stm32/clock' },
          { title: '启动流程：启动文件、向量表与链接脚本', path: 'stm32/startup' },
          { title: 'GPIO 与 HAL 库', path: 'stm32/gpio-hal' },
          { title: '寄存器、标准库与 HAL：怎么选', path: 'stm32/hal-vs-reg' }
        ]
      },
      {
        title: '核心机制', children: [
          { title: 'Cortex-M 内核：寄存器、特权级与异常入栈', path: 'stm32/cortex-m' },
          { title: 'NVIC 与外部中断', path: 'stm32/nvic' },
          { title: '定时器：PWM 与输入捕获', path: 'stm32/timer' },
          { title: 'USART 与 DMA', path: 'stm32/usart-dma' }
        ]
      }
    ]
  },
  {
    id: 'periph', title: '④ 外设与接口', desc: 'ADC、总线、存储、驱动与低功耗：把芯片能力和外部世界接成完整系统',
    children: [
      {
        title: '模拟量与传感器', children: [
          { title: 'ADC 与 DMA 采样', path: 'periph/adc-dma' },
          { title: '传感器数据处理：滤波、标定与定点运算', path: 'periph/sensor-filter' },
          { title: '传感器接口与保护电路', path: 'circuit/sensor-interface' }
        ]
      },
      {
        title: '总线与存储', children: [
          { title: 'I2C 与 SPI 总线', path: 'periph/i2c-spi' },
          { title: 'Flash、EEPROM 与数据存储', path: 'periph/storage' },
          { title: 'SPI NOR Flash 驱动：命令、擦写与磨损均衡', path: 'periph/spi-flash' }
        ]
      },
      {
        title: '通信协议', children: [
          { title: '串口帧协议设计与 Modbus RTU', path: 'periph/modbus' },
          { title: 'RS485 与 CAN 总线', path: 'periph/rs485-can' },
          { title: 'USB 设备入门：枚举、描述符与 CDC / HID', path: 'periph/usb' },
          { title: '无线通信选型：蓝牙、Wi-Fi、LoRa 与 ESP32', path: 'periph/wireless' }
        ]
      },
      {
        title: '传感器与显示', children: [
          { title: '常用传感器速查与接口', path: 'periph/sensors' },
          { title: '显示器件：LCD1602、OLED 与 TFT', path: 'periph/display' }
        ]
      },
      {
        title: '驱动与低功耗', children: [
          { title: '继电器与电机驱动电路', path: 'circuit/driver' },
          { title: '步进电机：驱动、细分与加减速', path: 'periph/stepper' },
          { title: 'RTC、看门狗与低功耗', path: 'periph/rtc-lp' }
        ]
      }
    ]
  },
  {
    id: 'tools', title: '⑤ 工具与调试', desc: '工具链、仿真器、逻辑分析仪、构建系统与 Bootloader：让问题可复现、可定位',
    children: [
      {
        title: '开发与调试', children: [
          { title: 'Keil、VSCode 与 PlatformIO', path: 'tools/ide' },
          { title: '调试：仿真器、逻辑分析仪与示波器', path: 'tools/debug' },
          { title: 'HardFault 排查：从栈帧定位出错指令', path: 'tools/hardfault' },
          { title: '日志与串口打印调试', path: 'tools/log' }
        ]
      },
      {
        title: '工程化', children: [
          { title: '构建：CMake、Makefile 与 Git', path: 'tools/build' },
          { title: '烧录与 Bootloader', path: 'tools/bootloader' },
          { title: 'OTA 升级：双分区、校验与回滚', path: 'tools/ota' },
          { title: '嵌入式单元测试与硬件在环', path: 'tools/test' }
        ]
      }
    ]
  },
  {
    id: 'rtos', title: '⑥ 裸机与 RTOS', desc: '从超级循环走到 FreeRTOS：什么时候需要调度器，以及优先级反转怎么发生',
    children: [
      {
        title: '系统结构', children: [
          { title: '裸机架构与状态机', path: 'rtos/baremetal' },
          { title: '中断服务程序设计：共享数据、临界区与竞态', path: 'rtos/isr-design' },
          { title: 'FreeRTOS：任务、同步与优先级反转', path: 'rtos/freertos' },
          { title: 'FreeRTOS 通信深入：队列、信号量、互斥量与任务通知', path: 'rtos/rtos-ipc' },
          { title: '环形缓冲区与生产者-消费者', path: 'rtos/ringbuffer' }
        ]
      }
    ]
  },
  {
    id: 'project', title: '⑦ 项目实战', desc: '三个能跑通的小项目：传感器节点、菜单界面、电机闭环控制',
    children: [
      {
        title: '从零到一', children: [
          { title: '温湿度监测节点', path: 'project/sensor-node' },
          { title: 'OLED 菜单与人机交互', path: 'project/oled-menu' },
          { title: '电机控制与 PID 小车', path: 'project/motor-pid' },
          { title: '数据采集器：SD 卡、RTC 与掉电保护', path: 'project/data-logger' },
          { title: '联网节点：ESP32 与 MQTT', path: 'project/mqtt-node' }
        ]
      }
    ]
  },
  {
    id: 'advanced', title: '⑧ 深入与可靠性', desc: '内存布局、实时性、EMC 与现场失效：从「能跑」走到「稳定跑」',
    children: [
      {
        title: '底层深入', children: [
          { title: '内存、栈与堆优化', path: 'advanced/memory' },
          { title: '嵌入式 C 的陷阱：整数提升、对齐、字节序与未定义行为', path: 'advanced/c-ub' },
          { title: '实时性、EMC 与可靠性', path: 'advanced/reliability' },
          { title: '低功耗设计：从电流预算到睡眠策略', path: 'advanced/low-power' },
          { title: 'PCB 设计入门要点：布局、回流与地', path: 'advanced/pcb' },
          { title: '嵌入式面试高频题与答题思路', path: 'advanced/interview' }
        ]
      }
    ]
  }
];
