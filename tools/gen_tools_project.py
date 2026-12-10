#!/usr/bin/env python3
"""生成「工具与调试」「项目实战」「深入与可靠性」共 9 篇。"""
from pagegen import write, fig

# 页内第二张图：手写 SVG（pagegen.fig 只画单行方块流程图）。
# 规范见 WRITING_GUIDE.md：figure 内不能有空行，svg 不写 width/height，颜色只用 class。
FIG_TOOLCHAIN = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：从源码到烧录文件，每一步产出什么">
<text class="th" x="380" y="30" text-anchor="middle">每一步的产物，决定了出错时该看哪个文件</text>
<rect class="b1" x="30" y="62" width="110" height="46" rx="9"/>
<text class="ts" x="85" y="85" text-anchor="middle" dominant-baseline="middle">.c / .h</text>
<line class="la" x1="140" y1="85" x2="166" y2="85" marker-end="url(#arr-a)"/>
<rect class="b2" x="170" y="62" width="110" height="46" rx="9"/>
<text class="ts" x="225" y="85" text-anchor="middle" dominant-baseline="middle">.o 目标文件</text>
<line class="la" x1="280" y1="85" x2="306" y2="85" marker-end="url(#arr-a)"/>
<rect class="b3" x="310" y="62" width="130" height="46" rx="9"/>
<text class="ts" x="375" y="85" text-anchor="middle" dominant-baseline="middle">.elf 带调试信息</text>
<line class="la" x1="440" y1="85" x2="466" y2="85" marker-end="url(#arr-a)"/>
<rect class="b5" x="470" y="62" width="130" height="46" rx="9"/>
<text class="ts" x="535" y="85" text-anchor="middle" dominant-baseline="middle">.hex / .bin</text>
<line class="la" x1="600" y1="85" x2="626" y2="85" marker-end="url(#arr-a)"/>
<rect class="b1" x="630" y="62" width="100" height="46" rx="9"/>
<text class="ts" x="680" y="85" text-anchor="middle" dominant-baseline="middle">烧进芯片</text>
<text class="ts" x="155" y="130" text-anchor="middle">编译</text>
<text class="ts" x="295" y="130" text-anchor="middle">链接</text>
<text class="ts" x="455" y="130" text-anchor="middle">objcopy</text>
<text class="ts" x="615" y="130" text-anchor="middle">下载</text>
<rect class="bg" x="30" y="150" width="350" height="86" rx="9"/>
<text class="tb" x="205" y="172" text-anchor="middle" dominant-baseline="middle">报错在哪一步</text>
<text class="ts" x="205" y="196" text-anchor="middle" dominant-baseline="middle">undefined reference → 链接步</text>
<text class="ts" x="205" y="218" text-anchor="middle" dominant-baseline="middle">语法 / 类型错误 → 编译步</text>
<rect class="bg" x="400" y="150" width="330" height="86" rx="9"/>
<text class="tb" x="565" y="172" text-anchor="middle" dominant-baseline="middle">调试要用哪个文件</text>
<text class="ts" x="565" y="196" text-anchor="middle" dominant-baseline="middle">.elf 才有符号表和行号</text>
<text class="ts" x="565" y="218" text-anchor="middle" dominant-baseline="middle">.bin 只有裸数据，无法反查</text>
<rect class="bg" x="40" y="250" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="268" text-anchor="middle" dominant-baseline="middle">链接脚本决定代码和数据落在哪个地址，它是 .elf 这一步的关键输入</text>
<text class="ts" x="380" y="286" text-anchor="middle" dominant-baseline="middle">烧录给芯片的是 .bin，但定位问题要留着对应那一版的 .elf 和 .map</text>
</svg>
<figcaption>图 2：四段流水线。看懂报错属于哪一段，能省掉大半查错时间</figcaption>
</figure>'''

FIG_GIT_SCOPE = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：固件工程里该提交和该忽略的文件">
<text class="th" x="380" y="30" text-anchor="middle">判断标准：能不能由别的文件重新生成</text>
<rect class="b2" x="36" y="56" width="340" height="190" rx="10"/>
<text class="tb" x="206" y="80" text-anchor="middle" dominant-baseline="middle">要提交（人写的 / 决定结果的）</text>
<text class="ts" x="206" y="110" text-anchor="middle" dominant-baseline="middle">源码与头文件 .c / .h</text>
<text class="ts" x="206" y="136" text-anchor="middle" dominant-baseline="middle">启动文件、链接脚本 .ld / .sct</text>
<text class="ts" x="206" y="162" text-anchor="middle" dominant-baseline="middle">构建脚本 Makefile / CMakeLists</text>
<text class="ts" x="206" y="188" text-anchor="middle" dominant-baseline="middle">platformio.ini、CubeMX 的 .ioc</text>
<text class="ts" x="206" y="214" text-anchor="middle" dominant-baseline="middle">用到的第三方库源码或版本号</text>
<rect class="b4" x="384" y="56" width="340" height="190" rx="10"/>
<text class="tb" x="554" y="80" text-anchor="middle" dominant-baseline="middle">要忽略（能重新生成的）</text>
<text class="ts" x="554" y="110" text-anchor="middle" dominant-baseline="middle">编译产物 .o / .elf / .hex / .bin</text>
<text class="ts" x="554" y="136" text-anchor="middle" dominant-baseline="middle">构建目录 build / Debug / Release</text>
<text class="ts" x="554" y="162" text-anchor="middle" dominant-baseline="middle">IDE 个人配置与窗口状态</text>
<text class="ts" x="554" y="188" text-anchor="middle" dominant-baseline="middle">.map / .lst 等中间报告</text>
<text class="ts" x="554" y="214" text-anchor="middle" dominant-baseline="middle">本地路径、密钥、串口号配置</text>
<rect class="bg" x="40" y="260" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="277" text-anchor="middle" dominant-baseline="middle">例外：发布出去的那一版 .bin 和 .map 要单独归档，不进仓库但要留得住</text>
</svg>
<figcaption>图 2：一条判断线就够——这个文件丢了，能不能用仓库里剩下的东西原样造回来</figcaption>
</figure>'''

FIG_FAULT_STACK = '''<figure class="fig">
<svg viewBox="0 0 760 330" class="dg" role="img" aria-label="图 2：Cortex-M 进异常时自动压栈的八个寄存器">
<text class="th" x="380" y="30" text-anchor="middle">出错现场就在栈里，PC 告诉你死在哪一行</text>
<text class="ts" x="150" y="58" text-anchor="middle">栈顶（SP 指向这里）</text>
<rect class="b1" x="60" y="70" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="83" text-anchor="middle" dominant-baseline="middle">R0</text>
<rect class="b1" x="60" y="100" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="113" text-anchor="middle" dominant-baseline="middle">R1</text>
<rect class="b1" x="60" y="130" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="143" text-anchor="middle" dominant-baseline="middle">R2</text>
<rect class="b1" x="60" y="160" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="173" text-anchor="middle" dominant-baseline="middle">R3</text>
<rect class="b1" x="60" y="190" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="203" text-anchor="middle" dominant-baseline="middle">R12</text>
<rect class="b3" x="60" y="220" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="233" text-anchor="middle" dominant-baseline="middle">LR</text>
<rect class="b4" x="60" y="250" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="263" text-anchor="middle" dominant-baseline="middle">PC</text>
<rect class="b1" x="60" y="280" width="180" height="26" rx="5"/>
<text class="tm" x="150" y="293" text-anchor="middle" dominant-baseline="middle">xPSR</text>
<line class="la" x1="244" y1="233" x2="300" y2="233" marker-end="url(#arr-a)"/>
<text class="ta" x="306" y="233" dominant-baseline="middle">调用者的返回地址——谁调用了出错的函数</text>
<line class="la" x1="244" y1="263" x2="300" y2="263" marker-end="url(#arr-a)"/>
<text class="ta" x="306" y="263" dominant-baseline="middle">出错指令的地址——拿它去 .map 里查行号</text>
<rect class="bg" x="300" y="70" width="420" height="140" rx="9"/>
<text class="tb" x="510" y="92" text-anchor="middle" dominant-baseline="middle">怎么把这八个字拿出来</text>
<text class="ts" x="510" y="118" text-anchor="middle" dominant-baseline="middle">看 LR 的 bit2：0 用 MSP，1 用 PSP</text>
<text class="ts" x="510" y="142" text-anchor="middle" dominant-baseline="middle">按这个栈指针取出整个帧，重点读 PC</text>
<text class="ts" x="510" y="166" text-anchor="middle" dominant-baseline="middle">再查 CFSR 知道是取指、访存还是除零</text>
<text class="ts" x="510" y="190" text-anchor="middle" dominant-baseline="middle">把 PC 和 CFSR 存进 Flash，现场也能查</text>
</svg>
<figcaption>图 2：HardFault 不是黑盒。硬件已经把现场压进栈了，关键是知道去哪儿取</figcaption>
</figure>'''

FIG_FLASH_LAYOUT = '''<figure class="fig">
<svg viewBox="0 0 760 310" class="dg" role="img" aria-label="图 2：Bootloader 与 App 的 Flash 分区和跳转时的向量表重定位">
<text class="th" x="380" y="30" text-anchor="middle">两段程序共用一块 Flash，各有各的向量表</text>
<text class="ts" x="46" y="80" dominant-baseline="middle">0x08000000</text>
<rect class="b1" x="150" y="62" width="200" height="54" rx="9"/>
<text class="tb" x="250" y="80" text-anchor="middle" dominant-baseline="middle">Bootloader</text>
<text class="ts" x="250" y="100" text-anchor="middle" dominant-baseline="middle">上电先跑这里，不轻易升级</text>
<text class="ts" x="46" y="146" dominant-baseline="middle">0x08008000</text>
<rect class="b2" x="150" y="128" width="200" height="54" rx="9"/>
<text class="tb" x="250" y="146" text-anchor="middle" dominant-baseline="middle">App</text>
<text class="ts" x="250" y="166" text-anchor="middle" dominant-baseline="middle">业务代码，可被覆盖升级</text>
<text class="ts" x="46" y="212" dominant-baseline="middle">0x0803F800</text>
<rect class="b3" x="150" y="194" width="200" height="54" rx="9"/>
<text class="tb" x="250" y="212" text-anchor="middle" dominant-baseline="middle">参数区</text>
<text class="ts" x="250" y="232" text-anchor="middle" dominant-baseline="middle">升级标志、版本号、配置</text>
<line class="la" x1="350" y1="89" x2="400" y2="140" marker-end="url(#arr-a)"/>
<rect class="bg" x="400" y="62" width="320" height="186" rx="9"/>
<text class="tb" x="560" y="86" text-anchor="middle" dominant-baseline="middle">跳转时必须做的四件事</text>
<text class="ts" x="560" y="114" text-anchor="middle" dominant-baseline="middle">① 关中断，停掉已开的外设</text>
<text class="ts" x="560" y="140" text-anchor="middle" dominant-baseline="middle">② SCB-&gt;VTOR 指向 App 起始地址</text>
<text class="ts" x="560" y="166" text-anchor="middle" dominant-baseline="middle">③ 用 App 向量表第 0 项设 MSP</text>
<text class="ts" x="560" y="192" text-anchor="middle" dominant-baseline="middle">④ 取第 1 项作为入口地址跳过去</text>
<text class="ta" x="560" y="222" text-anchor="middle" dominant-baseline="middle">漏掉 ② 的后果：中断跳回 Bootloader</text>
<rect class="bg" x="40" y="262" width="680" height="42" rx="9"/>
<text class="ts" x="380" y="280" text-anchor="middle" dominant-baseline="middle">App 的链接脚本起始地址必须和这里的分区一致，否则跳过去就跑飞</text>
<text class="ts" x="380" y="298" text-anchor="middle" dominant-baseline="middle">跳转前先校验 App 的栈顶值是否落在 RAM 范围内，这一步能挡住大部分变砖</text>
</svg>
<figcaption>图 2：分区表和链接脚本必须对得上。向量表重定位是最容易漏的一步</figcaption>
</figure>'''

FIG_PID_STEP = '''<figure class="fig">
<svg viewBox="0 0 760 310" class="dg" role="img" aria-label="图 2：只用 P、加上 I、再加上 D 的阶跃响应对比">
<text class="th" x="380" y="30" text-anchor="middle">三项各治一个毛病</text>
<line class="l" x1="110" y1="240" x2="680" y2="240" marker-end="url(#arr)"/>
<line class="l" x1="110" y1="240" x2="110" y2="60" marker-end="url(#arr)"/>
<text class="ts" x="688" y="240" dominant-baseline="middle">t</text>
<line class="ld" x1="110" y1="100" x2="660" y2="100"/>
<text class="ts" x="668" y="100" dominant-baseline="middle">目标值</text>
<line class="l" x1="130" y1="240" x2="190" y2="140"/>
<line class="l" x1="190" y1="140" x2="260" y2="128"/>
<line class="l" x1="260" y1="128" x2="660" y2="126"/>
<text class="ts" x="500" y="142" dominant-baseline="middle">只用 P：留一截稳态误差</text>
<line class="l" x1="130" y1="240" x2="200" y2="112"/>
<line class="l" x1="200" y1="112" x2="240" y2="74"/>
<line class="l" x1="240" y1="74" x2="300" y2="112"/>
<line class="l" x1="300" y1="112" x2="360" y2="94"/>
<line class="l" x1="360" y1="94" x2="440" y2="102"/>
<line class="l" x1="440" y1="102" x2="660" y2="100"/>
<text class="ts" x="250" y="62" text-anchor="middle">加 I：误差被消掉，但超调了</text>
<line class="la" x1="130" y1="240" x2="210" y2="118"/>
<line class="la" x1="210" y1="118" x2="270" y2="98"/>
<line class="la" x1="270" y1="98" x2="340" y2="101"/>
<line class="la" x1="340" y1="101" x2="660" y2="100"/>
<text class="ta" x="370" y="80" dominant-baseline="middle">再加 D：把超调压下去</text>
<rect class="bg" x="40" y="256" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="274" text-anchor="middle" dominant-baseline="middle">P 管「现在差多少」，I 管「一直差着没补上」，D 管「正在冲过头」</text>
<text class="ts" x="380" y="292" text-anchor="middle" dominant-baseline="middle">整定顺序也按这个来：先 P 调到轻微振荡，再加 I 消误差，最后用 D 收超调</text>
</svg>
<figcaption>图 2：三条曲线对应整定的三个阶段。看懂它们的区别，调参就不是碰运气</figcaption>
</figure>'''

FIG_MENU_TREE = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：菜单树与四个按键事件引起的状态转移">
<text class="th" x="380" y="30" text-anchor="middle">菜单就是一棵树，按键决定往哪走</text>
<rect class="b1" x="300" y="58" width="160" height="38" rx="8"/>
<text class="ts" x="380" y="77" text-anchor="middle" dominant-baseline="middle">主界面</text>
<line class="la" x1="380" y1="96" x2="380" y2="118" marker-end="url(#arr-a)"/>
<text class="ta" x="392" y="110" dominant-baseline="middle">ENTER</text>
<rect class="b2" x="180" y="120" width="150" height="38" rx="8"/>
<text class="ts" x="255" y="139" text-anchor="middle" dominant-baseline="middle">设置</text>
<rect class="b2" x="430" y="120" width="150" height="38" rx="8"/>
<text class="ts" x="505" y="139" text-anchor="middle" dominant-baseline="middle">查看数据</text>
<line class="la" x1="330" y1="139" x2="426" y2="139" marker-end="url(#arr-a)"/>
<text class="ta" x="378" y="128" text-anchor="middle">UP / DOWN</text>
<line class="la" x1="255" y1="158" x2="255" y2="180" marker-end="url(#arr-a)"/>
<rect class="b3" x="150" y="182" width="210" height="38" rx="8"/>
<text class="ts" x="255" y="201" text-anchor="middle" dominant-baseline="middle">设置 · 采样周期</text>
<rect class="bg" x="430" y="182" width="290" height="38" rx="8"/>
<text class="ts" x="575" y="201" text-anchor="middle" dominant-baseline="middle">BACK 一律回父节点，出栈即可</text>
<line class="la" x1="150" y1="201" x2="110" y2="201" marker-end="url(#arr-a)"/>
<text class="ts" x="104" y="201" text-anchor="end">BACK</text>
<rect class="bg" x="40" y="242" width="680" height="44" rx="9"/>
<text class="ts" x="380" y="260" text-anchor="middle" dominant-baseline="middle">每层只存「标题数组 + 父节点」，进入压栈、返回出栈，四个事件走完全部逻辑</text>
<text class="ts" x="380" y="278" text-anchor="middle" dominant-baseline="middle">这样加一个菜单项只改数据表，不用再写一份按键判断——界面越多越划算</text>
</svg>
<figcaption>图 2：把菜单写成数据而不是代码。加菜单项时改的是表，不是 if-else</figcaption>
</figure>'''

FIG_FRAME_LAYOUT = '''<figure class="fig">
<svg viewBox="0 0 760 300" class="dg" role="img" aria-label="图 2：一帧上报数据的字节布局">
<text class="th" x="380" y="30" text-anchor="middle">先把一帧的字节排好，两端才不会扯皮</text>
<rect class="b1" x="40" y="62" width="90" height="44" rx="7"/>
<text class="ts" x="85" y="78" text-anchor="middle" dominant-baseline="middle">帧头</text>
<text class="tm" x="85" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b2" x="134" y="62" width="90" height="44" rx="7"/>
<text class="ts" x="179" y="78" text-anchor="middle" dominant-baseline="middle">设备 ID</text>
<text class="tm" x="179" y="96" text-anchor="middle" dominant-baseline="middle">4 B</text>
<rect class="b2" x="228" y="62" width="90" height="44" rx="7"/>
<text class="ts" x="273" y="78" text-anchor="middle" dominant-baseline="middle">序号</text>
<text class="tm" x="273" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b3" x="322" y="62" width="100" height="44" rx="7"/>
<text class="ts" x="372" y="78" text-anchor="middle" dominant-baseline="middle">时间戳</text>
<text class="tm" x="372" y="96" text-anchor="middle" dominant-baseline="middle">4 B</text>
<rect class="b5" x="426" y="62" width="110" height="44" rx="7"/>
<text class="ts" x="481" y="78" text-anchor="middle" dominant-baseline="middle">温度 ×100</text>
<text class="tm" x="481" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b5" x="540" y="62" width="110" height="44" rx="7"/>
<text class="ts" x="595" y="78" text-anchor="middle" dominant-baseline="middle">电压 mV</text>
<text class="tm" x="595" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<rect class="b4" x="654" y="62" width="76" height="44" rx="7"/>
<text class="ts" x="692" y="78" text-anchor="middle" dominant-baseline="middle">CRC</text>
<text class="tm" x="692" y="96" text-anchor="middle" dominant-baseline="middle">2 B</text>
<text class="ta" x="380" y="130" text-anchor="middle">一帧共 18 字节</text>
<rect class="bg" x="40" y="148" width="680" height="110" rx="9"/>
<text class="tb" x="380" y="170" text-anchor="middle" dominant-baseline="middle">四条约定要先写进文档</text>
<text class="ts" x="380" y="194" text-anchor="middle" dominant-baseline="middle">字节序：统一用大端或小端，别一个字段一个样</text>
<text class="ts" x="380" y="216" text-anchor="middle" dominant-baseline="middle">定点而非浮点：温度 ×100 存整数，省带宽也避开浮点差异</text>
<text class="ts" x="380" y="238" text-anchor="middle" dominant-baseline="middle">序号用来发现丢帧，时间戳用来排序和补数</text>
<rect class="bg" x="40" y="266" width="680" height="28" rx="9"/>
<text class="ts" x="380" y="281" text-anchor="middle" dominant-baseline="middle">留两个字节的保留位，下次加字段时就不用改协议版本</text>
</svg>
<figcaption>图 2：一帧 18 字节的布局。协议是两端的合同，先定下来再写代码</figcaption>
</figure>'''

FIG_RAM_LAYOUT = '''<figure class="fig">
<svg viewBox="0 0 760 320" class="dg" role="img" aria-label="图 2：RAM 的分区与堆栈相向生长">
<text class="th" x="380" y="30" text-anchor="middle">堆和栈朝对方长，撞上时没有任何提示</text>
<text class="ts" x="60" y="80" text-anchor="end">低地址</text>
<rect class="b1" x="80" y="62" width="560" height="36" rx="7"/>
<text class="ts" x="360" y="80" text-anchor="middle" dominant-baseline="middle">.data　已初始化的全局变量（启动时从 Flash 拷过来）</text>
<rect class="b2" x="80" y="102" width="560" height="36" rx="7"/>
<text class="ts" x="360" y="120" text-anchor="middle" dominant-baseline="middle">.bss　未初始化的全局变量（启动时清零）</text>
<rect class="b3" x="80" y="142" width="560" height="36" rx="7"/>
<text class="ts" x="360" y="160" text-anchor="middle" dominant-baseline="middle">heap　malloc 从这里往上拿</text>
<line class="la" x1="660" y1="178" x2="660" y2="146" marker-end="url(#arr-a)"/>
<text class="ta" x="668" y="162" dominant-baseline="middle">向上长</text>
<rect class="bg" x="80" y="182" width="560" height="46" rx="7"/>
<text class="ts" x="360" y="205" text-anchor="middle" dominant-baseline="middle">空闲区　两边都往这里挤，谁也不知道还剩多少</text>
<rect class="b4" x="80" y="232" width="560" height="36" rx="7"/>
<text class="ts" x="360" y="250" text-anchor="middle" dominant-baseline="middle">stack　局部变量、函数调用、中断现场</text>
<line class="la" x1="660" y1="232" x2="660" y2="264" marker-end="url(#arr-a)"/>
<text class="ta" x="668" y="248" dominant-baseline="middle">向下长</text>
<text class="ts" x="60" y="250" text-anchor="end">高地址</text>
<rect class="bg" x="40" y="280" width="680" height="34" rx="9"/>
<text class="ts" x="380" y="297" text-anchor="middle" dominant-baseline="middle">撞上时不会报错，只会把对方的数据改掉——现象是某个无关变量自己变了值</text>
</svg>
<figcaption>图 2：中间那块空闲区是两边共用的。map 文件只告诉你静态占用，动态部分要自己量</figcaption>
</figure>'''

FIG_WORST_CASE = '''<figure class="fig">
<svg viewBox="0 0 760 290" class="dg" role="img" aria-label="图 2：最坏响应时间由哪几段累加而成">
<text class="th" x="380" y="30" text-anchor="middle">最坏响应时间 = 这四段相加，不是只看执行时间</text>
<rect class="b3" x="60" y="70" width="130" height="44" rx="8"/>
<text class="ts" x="125" y="86" text-anchor="middle" dominant-baseline="middle">① 关中断期间</text>
<text class="ts" x="125" y="104" text-anchor="middle" dominant-baseline="middle">临界区最长多久</text>
<line class="la" x1="190" y1="92" x2="212" y2="92" marker-end="url(#arr-a)"/>
<rect class="b4" x="216" y="70" width="140" height="44" rx="8"/>
<text class="ts" x="286" y="86" text-anchor="middle" dominant-baseline="middle">② 更高优先级中断</text>
<text class="ts" x="286" y="104" text-anchor="middle" dominant-baseline="middle">它们先跑完</text>
<line class="la" x1="356" y1="92" x2="378" y2="92" marker-end="url(#arr-a)"/>
<rect class="b1" x="382" y="70" width="140" height="44" rx="8"/>
<text class="ts" x="452" y="86" text-anchor="middle" dominant-baseline="middle">③ 进出中断的开销</text>
<text class="ts" x="452" y="104" text-anchor="middle" dominant-baseline="middle">压栈、取向量</text>
<line class="la" x1="522" y1="92" x2="544" y2="92" marker-end="url(#arr-a)"/>
<rect class="b2" x="548" y="70" width="150" height="44" rx="8"/>
<text class="ts" x="623" y="86" text-anchor="middle" dominant-baseline="middle">④ 自己的处理时间</text>
<text class="ts" x="623" y="104" text-anchor="middle" dominant-baseline="middle">这才是大家会估的</text>
<text class="ta" x="380" y="142" text-anchor="middle">多数人只估了第 ④ 段，结果现场延迟是估算值的好几倍</text>
<rect class="bg" x="40" y="160" width="680" height="118" rx="9"/>
<text class="tb" x="380" y="182" text-anchor="middle" dominant-baseline="middle">所以优化要按段下手</text>
<text class="ts" x="380" y="206" text-anchor="middle" dominant-baseline="middle">① 缩短临界区：关中断只包住真正不可打断的几行</text>
<text class="ts" x="380" y="228" text-anchor="middle" dominant-baseline="middle">② 清点高优先级中断：别把不紧急的事放在高优先级</text>
<text class="ts" x="380" y="250" text-anchor="middle" dominant-baseline="middle">④ 长计算拆成状态机，搬运交给 DMA</text>
<text class="ts" x="380" y="270" text-anchor="middle" dominant-baseline="middle">测量：进中断翻转 GPIO，用逻辑分析仪统计脉宽最大值，而不是平均值</text>
</svg>
<figcaption>图 2：四段相加才是真正的响应时间。前三段看不见，却经常比第四段还长</figcaption>
</figure>'''

write(
    'tools/ide', '基础', ['Keil', 'VSCode', 'PlatformIO', '工具链', '编译'],
    'Keil MDK 与 VSCode + PlatformIO 的取舍：编译、烧录、调试分别由谁负责，以及新建工程要检查什么。',
    'Keil、VSCode 与 PlatformIO',
    ['IDE 只是外壳：真正工作的是编译器、链接器、烧录工具和调试器。',
     'Keil 对 51 与 STM32 支持成熟、调试体验稳；VSCode + PlatformIO 跨平台、依赖管理更清晰。',
     '新建工程先确认芯片型号、时钟与烧录算法，比先写代码更重要。'],
    [
        ('## 一、工具链的四段',
         '| 阶段 | 输入 | 输出 | 常见工具 |\n| --- | --- | --- | --- |\n'
         '| 预处理/编译 | `.c` `.h` | `.o` | armcc / armclang / gcc |\n'
         '| 链接 | `.o` + 启动文件 | `.elf` / `.axf` | 链接脚本决定内存布局 |\n'
         '| 转换 | `.elf` | `.hex` / `.bin` | objcopy / fromelf |\n'
         '| 烧录 | `.hex` / `.bin` | 芯片 Flash | ST-Link / J-Link / 串口 |\n\n'
         '理解这四段，才能判断「编译过了但烧不进去」是哪一环的问题。\n\n'
         + FIG_TOOLCHAIN + '\n\n'
         '知道产物属于哪一段，报错就好读了：**`undefined reference` 一定是链接步**（编译器认得这个符号的声明，但没人提供定义），而类型不匹配、少分号这类是编译步。把这两类分开，就不会对着编译错误去翻链接脚本。\n\n'
         '另一个常被忽略的点：**烧进芯片的是 `.bin`，但能用来定位问题的是 `.elf` 和 `.map`**。`.bin` 只有裸数据，没有符号表也没有行号信息。所以每发布一版固件，都要把对应那一版的 `.elf` 和 `.map` 一起归档——半年后现场报一个 HardFault，你需要的正是当时那份。\n\n'
         '> [!TIP] 先让命令行能编过\n'
         '> IDE 把四段都藏在一个「Build」按钮后面，出问题时看不出卡在哪。用 Makefile 或 CMake 手动走一遍，每一步的输入输出都摆在眼前，以后无论换哪个 IDE 都知道它在替你做什么。'),

        ('## 二、Keil MDK 适合什么',
         '51 用 Keil C51，STM32 用 Keil MDK（ARM 版）。优点是安装即用、设备库齐全、调试外设寄存器方便。\n\n'
         '注意 License 与设备支持包版本；团队协作时要把 `.uvprojx` 与 `RTE` 配置一起纳入版本管理。'),
        ('## 三、VSCode + PlatformIO',
         'PlatformIO 用 `platformio.ini` 描述平台、板型、框架与依赖，跨平台一致性好。\n\n'
         '```ini\n[env:bluepill_f103c8]\nplatform = ststm32\nboard = bluepill_f103c8\nframework = stm32cube\nupload_protocol = stlink\n```\n\n'
         '缺点是首次下载工具链较慢，外设寄存器视图不如 Keil 直观；两者混用时要注意工程文件不要互相覆盖。'),
        ('## 四、新建工程的检查清单',
         '- 芯片型号与 Flash/RAM 容量是否匹配；\n'
         '- 系统时钟配置与实际晶振是否一致；\n'
         '- 调试接口（SWD/JTAG）引脚是否被占用；\n'
         '- 烧录算法是否选择了正确的 Flash 扇区；\n'
         '- 链接脚本里的栈/堆大小是否满足需求。'),
    ],
    fig(
        [(25, 68, 135, 46, '源码', '.c / .h', 'b1'),
         (190, 68, 135, 46, '编译链接', '.elf / .axf', 'b2'),
         (355, 68, 135, 46, '格式转换', '.hex / .bin', 'b3'),
         (520, 68, 110, 46, '烧录', 'ST-Link', 'b5'),
         (660, 68, 75, 46, '运行', '目标板', 'b1')],
        [(160, 91, 190, 91, 'l'), (325, 91, 355, 91, 'l'),
         (490, 91, 520, 91, 'l'), (630, 91, 660, 91, 'l')],
        '图 1：从源码到目标板的四段，问题定位要先确定卡在哪一段',
        head='IDE 不同，工具链的逻辑相同',
        foot='型号 · 时钟 · 烧录算法 · 链接脚本，是新建工程四项必查'),
    ('编译过了不等于能跑',
     ['链接脚本决定代码和数据放在哪，配置错了程序会跑飞。',
      '启动文件负责栈指针与中断向量表，换系列必须匹配。',
      '优化等级改变时序行为，调试时用 -O0、量产时再评估优化。'],
     ('先建最小工程', '只点灯的最小工程能跑，再逐步加外设，出问题范围小得多。')),
    ['芯片型号选错导致 Flash 算法不匹配', '时钟配置与实际晶振不一致', 'SWD 引脚被代码占用',
     '团队工程文件不完整', '栈大小沿用模板从不检查'],
    [('嵌入式工具链分为哪几段？',
      '编译、链接、格式转换、烧录；定位问题时要先确定是哪一段失败。'),
     ('Keil 与 PlatformIO 各适合什么？',
      'Keil 安装即用、寄存器调试方便，适合 51 与 STM32 快速开发；PlatformIO 跨平台、依赖描述清晰，适合工程化管理。'),
     ('新建 STM32 工程要检查什么？',
      '芯片型号与容量、系统时钟与晶振、调试引脚、烧录算法、链接脚本中的栈堆大小。'),
     ('为什么编译通过程序仍可能跑飞？',
      '链接脚本或启动文件不匹配、栈空间不足、时钟配置错误等都不会被编译器发现。')],
)

write(
    'tools/debug', '基础', ['调试', 'SWD', '逻辑分析仪', '示波器', '万用表'],
    '嵌入式调试工具怎么配合：万用表查电源、逻辑分析仪查数字时序、示波器查边沿与模拟量、调试器查程序状态。',
    '调试：仿真器、逻辑分析仪与示波器',
    ['不同工具回答不同问题：万用表看“有没有电”，逻辑分析仪看“数字时序对不对”，示波器看“信号质量好不好”。',
     '调试器只能看到程序状态，看不到线路上的真实电平；硬件问题要靠仪器。',
     '先复现再定位：能稳定复现的问题，通常已经解决了一半。'],
    [
        ('## 一、调试四件套',
         '| 工具 | 回答的问题 | 典型场景 |\n| --- | --- | --- |\n'
         '| 万用表 | 电压/通断对不对 | 电源、接地、断线 |\n'
         '| 逻辑分析仪 | 多路数字信号的时序 | I2C/SPI/UART 协议 |\n'
         '| 示波器 | 边沿、振铃、噪声 | 模拟信号、信号完整性 |\n'
         '| 调试器 | 变量、调用栈、断点 | 程序逻辑、HardFault |\n\n'
         '> [!TIP] 顺序别乱\n> 现象是“完全没反应”时，先拿万用表，不要先打断点。'),
        ('## 二、SWD 调试的坑',
         'SWD 只需 SWCLK、SWDIO 与 GND（通常还要 VCC 参考）。常见问题：\n\n'
         '- 程序里把 SWD 引脚复用成 GPIO，调试器连不上；\n'
         '- 目标板供电不足，调试器检测不到芯片；\n'
         '- NRST 被外部电路拉住，芯片一直复位。\n\n'
         '解决思路：降低优化等级、保留调试接口、用「connect under reset」方式连接。'),
        ('## 三、HardFault 怎么定位',
         'HardFault 常见原因是栈溢出、数组越界、访问未初始化外设、非对齐访问。\n\n'
         '步骤：\n\n'
         '1. 在 HardFault 处理函数里打印或保存 LR/PC；\n'
         '2. 用映射文件把 PC 对应到源码行；\n'
         '3. 检查栈使用量与局部大数组；\n'
         '4. 确认中断向量表与链接脚本一致。\n\n'
         + FIG_FAULT_STACK + '\n\n'
         'HardFault 不是黑盒。Cortex-M 进异常时，硬件**自动把八个寄存器压进栈**，出错现场完整地留在那里，关键是知道去哪儿取。\n\n'
         '用哪个栈指针，看进入异常时 LR 的 bit2：**0 表示用 MSP，1 表示用 PSP**。裸机程序一般是 MSP，跑了 RTOS 的任务上下文则是 PSP——取错了栈指针，读出来的就是一堆乱数。\n\n'
         '```c\n'
         'void HardFault_Handler(void) {\n'
         '    __asm volatile (\n'
         '        " tst lr, #4        \\n"   // 测 LR 的 bit2\n'
         '        " ite eq            \\n"\n'
         '        " mrseq r0, msp     \\n"   // bit2=0 用 MSP\n'
         '        " mrsne r0, psp     \\n"   // bit2=1 用 PSP\n'
         '        " b hardfault_dump  \\n"   // r0 就是栈帧地址\n'
         '    );\n'
         '}\n'
         '```\n\n'
         '拿到栈帧后，**第 7 个字（PC）就是出错指令的地址**，去 `.map` 里查就知道死在哪个函数。再读一下 `SCB->CFSR`，能进一步知道是取指失败、访存越界还是未对齐访问。\n\n'
         '> [!TIP] 把现场存进 Flash\n'
         '> 现场设备上没有调试器，所以在 `HardFault_Handler` 里把 PC、LR、CFSR 写进一块参数区，下次启动时打印出来。这一招能把「偶发死机、无法复现」变成「有地址可查」，是最划算的几十行代码之一。'),

        ('## 四、让问题可复现',
         '- 固定输入序列与时间基准；\n'
         '- 用环形日志记录关键事件，不要只靠 `printf`；\n'
         '- 保存失败时的外设寄存器快照；\n'
         '- 关闭编译优化或用 `-Og` 复现，避免优化改变时序。'),
    ],
    fig(
        [(25, 68, 140, 46, '现象', '板子没反应', 'b1'),
         (195, 68, 140, 46, '万用表', '电源 / 通断', 'b2'),
         (365, 68, 140, 46, '逻辑分析仪', '数字时序', 'b3'),
         (535, 68, 100, 46, '示波器', '边沿质量', 'b5'),
         (660, 68, 75, 46, '调试器', '程序状态', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (635, 91, 660, 91, 'l')],
        '图 1：按工具分层排查，先排除硬件再怀疑程序',
        head='调试器看不到线路，仪器看不到变量',
        foot='先电源、再时序、再信号质量、最后才是程序逻辑'),
    ('printf 也会改变时序',
     ['串口打印本身耗时，可能让竞态条件消失，产生“加了打印就不复现”的假象。',
      '用 GPIO 翻转 + 逻辑分析仪打点，对时序影响最小。',
      '环形缓冲区记录事件，事后再导出，比实时打印更适合高实时系统。'],
     ('先让问题稳定复现', '偶发问题最消耗时间；把触发条件记录下来再动手改代码。')),
    ['没量电源就怀疑代码', '把 SWD 引脚复用为普通 IO', '用 printf 定位高频竞态',
     'HardFault 只看现象不看 PC/LR', '调试器连不上就反复换线'],
    [('调试四件套分别回答什么问题？',
      '万用表看电源通断，逻辑分析仪看数字时序，示波器看边沿与模拟质量，调试器看程序状态。'),
     ('SWD 连不上芯片常见原因有哪些？',
      'SWD 引脚被复用、目标板供电不足、NRST 被拉住；可尝试 connect under reset。'),
     ('HardFault 定位的第一步是什么？',
      '在处理函数里保存或打印 LR/PC，再用映射文件定位到源码位置。'),
     ('为什么 printf 可能让问题不复现？',
      '打印本身耗时且改变执行时序，可能掩盖竞态条件；可用 GPIO 打点或环形日志替代。')],
)

write(
    'tools/build', '基础', ['CMake', 'Makefile', 'Git', '构建系统', '版本管理'],
    '嵌入式工程的构建与版本管理：Makefile/CMake 管什么、Git 该忽略什么、如何让编译结果与提交一一对应。',
    '构建：CMake、Makefile 与 Git',
    ['构建系统负责把源码、头文件路径与链接脚本组织成可重复的命令；IDE 工程文件不该是唯一真相。',
     'Git 里要提交源码与配置，忽略编译产物、烧录固件和 IDE 临时文件。',
     '固件版本要能回溯到代码提交，现场问题才查得清。'],
    [
        ('## 一、Makefile 解决什么',
         '一个最小 Makefile 至少需要：编译器、编译选项、头文件路径、源文件列表、链接脚本与烧录目标。\n\n'
         '```make\nCC = arm-none-eabi-gcc\nCFLAGS = -mcpu=cortex-m3 -mthumb -Os\nall: firmware.elf\nfirmware.elf: main.c\n\t$(CC) $(CFLAGS) -T linker.ld main.c -o $@\n```\n\n'
         '重点是**增量构建**：只重编改过的文件，省时间也让依赖关系显式化。'),
        ('## 二、CMake 适合什么',
         '跨 IDE、跨平台的工程更适合 CMake。它能生成 Makefile、Ninja 或 Keil 工程文件。\n\n'
         '典型做法：用 CMake 管理源文件列表与编译定义，IDE 工程文件作为生成物，不手工维护两份。'),
        ('## 三、Git 忽略什么',
         '```gitignore\nbuild/\n*.axf\n*.hex\n*.bin\n*.map\nDebug/\n.vscode/\n```\n\n'
         '需要提交的是：源码、头文件、启动文件、链接脚本、`platformio.ini` / `CMakeLists.txt`、CubeMX 配置 `.ioc`。\n\n'
         + FIG_GIT_SCOPE + '\n\n'
         '判断标准只有一条：**这个文件丢了，能不能用仓库里剩下的东西原样造回来？**能，就忽略；不能，就提交。\n\n'
         '按这条线一验就清楚：`.o` 和 `.elf` 能重新编出来，忽略；链接脚本决定内存布局、丢了编出来的固件就不一样，必须提交；CubeMX 的 `.ioc` 是生成代码的源头，也必须提交。\n\n'
         '有一类特别容易漏：**第三方库**。如果只在文档里写「用了 FreeRTOS v10.4」，而不把源码或精确版本锁进仓库，两年后再编译大概率编不出同样的固件。要么直接提交源码，要么用 submodule / 包管理锁住版本号。\n\n'
         '> [!IMPORTANT] 发布版的 .bin 和 .map 要单独归档\n'
         '> 它们不进仓库（会把仓库撑大、且每次编译都变），但必须留得住。现场拿到的只有一个版本号，你得能凭它找回当时的 `.map` 去查地址。常见做法是按版本号存到制品库或共享盘，和 Git tag 一一对应。'),
        ('## 四、版本与可追溯',
         '- 编译时把 Git commit hash 写进固件常量，启动时可通过串口读出；\n'
         '\n'
         '具体做法是让构建脚本把 hash 当宏传进去，源码里不写死：\n\n'
         '```makefile\n'
         'GIT_HASH := $(shell git rev-parse --short HEAD)\n'
         'DIRTY    := $(shell git diff --quiet || echo -dirty)\n'
         'CFLAGS   += -DFW_VERSION=\\"$(GIT_HASH)$(DIRTY)\\"\n'
         '```\n\n'
         '那个 `-dirty` 后缀很关键：它标记「编译时工作区还有没提交的改动」。现场拿到一个带 dirty 的固件，就知道这一版**无法从仓库复现**，省得照着 hash 去 checkout 然后发现对不上。\n\n'
         '> [!IMPORTANT] 版本号要能被程序自己读出来\n'
         '> 写在文档里、贴在外壳上的版本号都会和实物脱节。真正可靠的是固件启动时打印，或者提供一条查询命令。现场支持的第一句话永远是「你那台是什么版本」，这一句能不能快速回答，决定了后面排查的效率。\n\n'
         '- 发布标签用 `v1.2.0` 这类语义化版本；\n'
         '- 现场固件与提交一一对应，才能定位“这批设备跑的是哪版代码”。\n\n'
         '> [!NOTE] 不要只靠日期命名固件\n> 同一天可能编译多次；commit hash 才是唯一标识。'),
    ],
    fig(
        [(25, 68, 130, 46, '源码 / 配置', '纳入 Git', 'b1'),
         (185, 68, 130, 46, '构建系统', 'Make / CMake', 'b2'),
         (345, 68, 130, 46, '固件 elf/hex', '构建产物', 'b3'),
         (505, 68, 120, 46, '版本号', 'commit hash', 'b5'),
         (655, 68, 80, 46, '现场', '可追溯', 'b1')],
        [(155, 91, 185, 91, 'l'), (315, 91, 345, 91, 'l'),
         (475, 91, 505, 91, 'l'), (625, 91, 655, 91, 'l')],
        '图 1：从提交到现场固件的可追溯链路',
        head='可重复构建是工程化的第一步',
        foot='源码进 Git · 产物不进 Git · 固件带 commit hash'),
    ('链接脚本也要进版本库',
     ['链接脚本决定内存布局，改它等于改硬件行为，必须可 diff。',
      'CubeMX 重新生成代码可能覆盖手写配置，提交前要检查差异。',
      '不同优化等级生成的固件行为可能不同，发布配置要固定。'],
     ('固件版本号写进代码', '现场返修时，能读出 commit hash 比看文件名可靠得多。')),
    ['把 hex/bin 提交到 Git', 'IDE 临时文件全部入库', '链接脚本不在版本库里',
     '只按日期命名固件', 'Makefile 与 IDE 工程各维护一份源文件列表'],
    [('Makefile 在嵌入式工程里解决什么？',
      '组织编译选项、头文件路径、链接脚本与烧录命令，并实现增量构建，让构建可重复。'),
     ('Git 中应该忽略哪些文件？',
      '编译产物（axf/hex/bin/map）、构建目录、IDE 临时文件；源码、启动文件、链接脚本与配置应提交。'),
     ('为什么固件里要写 commit hash？',
      '现场固件与代码提交一一对应，出现问题时才能确定跑的是哪一版代码。'),
     ('CMake 相比手写 Makefile 的优势是什么？',
      '跨平台、可生成多种构建系统文件，适合跨 IDE 与多目标工程；源文件列表只需维护一份。')],
)

write(
    'tools/bootloader', '进阶', ['Bootloader', 'IAP', 'OTA', '固件升级', '回滚'],
    'Bootloader 与固件升级：向量表重定位、跳转条件、升级失败回滚，以及为什么“能写进去”不等于“能升级”。',
    '烧录与 Bootloader',
    ['Bootloader 是上电后先运行的一小段程序，负责检查升级标志并跳转到 App。',
     '跳转到 App 前必须关闭中断、重定位向量表、设置栈指针。',
     '可靠的升级方案必须有回滚：新固件校验失败就切回旧区。'],
    [
        ('## 一、内存分区',
         '典型布局：Bootloader 占 Flash 起始 16～32 KB，App 从偏移地址开始；再加一个备份区或下载区。\n\n'
         '链接脚本里的 `FLASH.origin` 与向量表偏移必须一致，否则中断会跳到旧地址。\n\n'
         + FIG_FLASH_LAYOUT + '\n\n'
         '三块分区各有各的要求：**Bootloader 要小而稳**（它一旦坏了就只能拆板子重烧，所以逻辑越简单越好，能不升级就不升级）；**App 要能被整体覆盖**；**参数区要独立成页**，因为 Flash 擦除是按页进行的，和 App 混在一页里就没法单独改。\n\n'
         '跳转那四步里，最容易漏的是 `SCB->VTOR`。漏了它程序照样能跳过去、main 也能跑，但**一旦发生中断就会跳回 Bootloader 的向量表**——现象是「跑一会儿就莫名其妙复位」，而且串口打印还停在 App 里，极具迷惑性。\n\n'
         '> [!CAUTION] 跳转前先验一下 App 是不是有效\n'
         '> App 向量表第 0 项是初始栈顶，它必须落在 RAM 地址范围内。'
         '> 开机先查这一项，不合理就说明 App 区是空的或者升级没写完，直接留在 Bootloader 里等重新升级。'
         '> 几行代码就能挡住大部分「升级断电变砖」。'),
        ('## 二、跳转的四步',
         '```c\n__disable_irq();\nSCB->VTOR = APP_ADDR;              // 重定位向量表\n__set_MSP(*(uint32_t*)APP_ADDR);   // 设置主栈指针\n((void(*)(void))(*(uint32_t*)(APP_ADDR + 4)))();\n```\n\n'
         '次序不能乱：先关中断避免跳转途中被打断；最后才跳。跳转前把用到的外设反初始化，避免状态残留。'),
        ('## 三、升级流程与回滚',
         '1. App 收到升级命令，写入新固件到下载区并标记“待升级”；\n'
         '2. 复位进入 Bootloader；\n'
         '3. 校验新固件 CRC 与版本号；\n'
         '4. 通过则拷贝到 App 区并清标志；失败则保持旧固件；\n'
         '5. 跳转 App。\n\n'
         '> [!CAUTION] 升级中断电\n> 拷贝过程中掉电可能破坏 App 区。双区方案（A/B 槽位交替）能避免，代价是 Flash 占用翻倍。'),
        ('## 四、OTA 的额外约束',
         '无线升级还要考虑：分片传输的序号与重传、签名的验签、断点续传、升级窗口与电量检查。\n\n'
         '签名验证必须在 Bootloader 里做；只在 App 里校验，攻击者绕过 App 就没用了。'),
    ],
    fig(
        [(25, 68, 140, 46, '上电', 'Bootloader', 'b1'),
         (195, 68, 140, 46, '检查标志', '是否有新固件', 'b2'),
         (365, 68, 140, 46, '校验 / 拷贝', 'CRC + 版本', 'b3'),
         (535, 68, 100, 46, '重定位向量', 'VTOR / MSP', 'b5'),
         (660, 68, 75, 46, '跳转 App', '正常运行', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (635, 91, 660, 91, 'l')],
        '图 1：Bootloader 的启动链路，任一步失败都应留在可恢复状态',
        head='升级可靠性的核心是“失败也不变砖”',
        foot='向量表 · 栈指针 · CRC · 回滚，四件事缺一不可'),
    ('向量表偏移与链接脚本要对上',
     ['App 链接脚本的起始地址必须与 Bootloader 跳转地址一致。',
      '中断向量表未重定位时，程序看似能跑，但一进中断就跑飞。',
      'Bootloader 使用到的外设要在跳转前恢复默认状态。'],
     ('A/B 槽位最稳', '能容忍升级中断电的方案，通常都靠两份固件加一个状态标记。')),
    ['跳转前没关中断', '向量表没重定位', '升级中途掉电没有回滚',
     '只在 App 里验签', 'App 链接地址与跳转地址不一致'],
    [('跳转到 App 前必须做哪些事？',
      '关中断、设置向量表偏移 VTOR、设置主栈指针 MSP、反初始化所用外设，最后跳转复位向量。'),
     ('为什么升级要有回滚机制？',
      '拷贝过程中掉电或新固件校验失败时，需要保留旧固件可用，否则设备变砖。'),
     ('向量表没重定位会怎样？',
      '程序可能正常运行，但中断到来时仍跳到 Bootloader 的向量表，造成跑飞或 HardFault。'),
     ('OTA 验签为什么必须在 Bootloader 里做？',
      '只在 App 里验签时，攻击者可以绕过 App 直接加载未签名固件；启动阶段才是可信根。')],
)

write(
    'project/sensor-node', '进阶', ['项目', '温湿度', 'I2C', '低功耗', '数据上报'],
    '温湿度监测节点：从传感器读取、数据校准到定时上报与低功耗，串起前面积累的 I2C、串口与休眠知识。',
    '温湿度监测节点',
    ['项目按「采样 → 校准 → 缓存 → 上报 → 休眠」五步拆，比写一个大循环更容易调试。',
     '传感器数据要带时间戳与状态位，失败时用上一次有效值并明确标记。',
     '低功耗节点的关键不是进休眠，而是把采样与上报的时序对齐。'],
    [
        ('## 一、需求与边界',
         '每 10 秒采一次温湿度，每分钟上报一次；串口输出到 PC，按键短按立即上报，长按进入校准模式。\n\n'
         '明确边界：传感器断线时不上报假数据；电源低于阈值时降低采样频率。\n\n'
         + FIG_FRAME_LAYOUT + '\n\n'
         '协议是两端的合同，**先把一帧的字节排好，再动手写代码**。等两边都写了一半再来对齐字段，返工量会大得多。有四条约定最好一开始就写进文档：\n\n'
         '1. **字节序统一。** 大端小端都行，但全协议必须一致。混用是跨平台联调时最常见的坑，现象是数值大小完全不对（0x0102 读成 0x0201）。\n'
         '2. **用定点不用浮点。** 温度存 `int16_t` 的「×100 整数」，既省带宽，又避开不同平台浮点表示的差异。\n'
         '3. **带序号。** 收端靠它发现丢帧，比事后对数据总量可靠得多。\n'
         '4. **留保留字节。** 预留两个字节，下次加字段时不用动协议版本，老设备也能继续跑。\n\n'
         '> [!TIP] 断线要上报「无效」，不要上报 0\n'
         '> 传感器断线时 ADC 往往读到 0 或满量程，直接上报会让服务端以为「温度确实是 0 度」。'
         '> 应该用一个约定的无效值（比如 0x8000）或单独一个状态字节标记，'
         '> 让收端能区分「测到 0」和「没测到」。'),
        ('## 二、模块划分',
         '| 模块 | 职责 | 依赖 |\n| --- | --- | --- |\n'
         '| sensor | I2C 读取原始值、校验 CRC | I2C 驱动 |\n'
         '| calib | 偏移与比例修正 | 配置存储 |\n'
         '| buffer | 环形缓存采样点 | 无 |\n'
         '| report | 组帧、串口 DMA 发送 | USART + DMA |\n'
         '| power | 决定何时进入 Stop | RTC |\n\n'
         '模块之间通过事件与队列通信，避免互相直接改全局变量。'),
        ('## 三、采样与校准',
         '传感器原始数据通常含 CRC。读失败时保留上一次有效值，并把状态位置为“stale”。\n\n'
         '校准用 `actual = raw * scale + offset`，参数存在 EEPROM 或 Flash 双槽位中，见 [Flash、EEPROM 与数据存储](#/periph/storage)。'),
        ('## 四、时序与功耗',
         '采样与上报共用同一个 RTC 唤醒节奏：每 10 秒唤醒采样，每 6 次唤醒上报一次。\n\n'
         '外设用完立即关闭时钟；I2C 上拉电阻在休眠时仍会耗电，超低功耗场景要考虑由 MCU 控制上拉电源。\n\n'
         '> [!TIP] 先做“常供电版”\n> 先把功能跑通，再逐步加低功耗。两者一起做，很难判断问题是逻辑还是休眠唤醒。'),
    ],
    fig(
        [(25, 68, 130, 46, 'RTC 唤醒', '10 秒周期', 'b1'),
         (185, 68, 130, 46, 'I2C 采样', '读原始值 + CRC', 'b2'),
         (345, 68, 130, 46, '校准缓存', '环形缓冲', 'b3'),
         (505, 68, 120, 46, '串口上报', 'DMA 发送', 'b5'),
         (655, 68, 80, 46, '再休眠', 'Stop 模式', 'b1')],
        [(155, 91, 185, 91, 'l'), (315, 91, 345, 91, 'l'),
         (475, 91, 505, 91, 'l'), (625, 91, 655, 91, 'l')],
        '图 1：一次完整的采样—上报—休眠周期',
        head='项目先拆模块，再谈优化',
        foot='失败要标记 stale · 参数要持久化 · 功能稳定后再做低功耗'),
    ('传感器失败不要造数据',
     ['把「读失败」明确上报为状态位，比填一个看起来合理的值更安全。',
      'I2C 总线锁死时按第 6 篇的恢复流程处理，并计入错误计数。',
      '环形缓存满时丢弃最旧数据，但要记录丢弃数量。'],
     ('低功耗是最后一步', '功能正确之前做功耗优化，只会让定位问题更难。')),
    ['传感器断线仍上报旧值但不标记', '采样与上报各自用独立延时循环',
     '休眠前没关外设时钟', '校准参数只放 RAM', '一开始就同时调功能和功耗'],
    [('温湿度节点可以按哪五步拆？',
      '采样、校准、缓存、上报、休眠；每步独立模块，通过事件与队列通信。'),
     ('传感器读取失败时应该怎么做？',
      '保留上一次有效值并把状态标记为 stale，明确上报异常，不能伪造正常数据。'),
     ('为什么建议先做常供电版本？',
      '先验证功能逻辑正确，再加低功耗；两者同时做时难以区分问题是逻辑还是休眠唤醒。'),
     ('采样与上报时序怎样对齐？',
      '用同一个 RTC 唤醒节奏，例如每 10 秒采样、每 6 次采样上报一次，避免各自用阻塞延时。')],
)

write(
    'project/oled-menu', '进阶', ['项目', 'OLED', '菜单', '状态机', '人机交互'],
    'OLED 菜单系统：用状态机管理界面层级、用事件驱动刷新，避免按键扫描与显示刷新互相阻塞。',
    'OLED 菜单与人机交互',
    ['菜单本质是一棵状态树：当前层级 + 光标位置 + 父节点，返回逻辑就清晰了。',
     '不要每轮全屏重绘：只在状态变化时刷新脏区域，降低 I2C/SPI 压力。',
     '按键事件要区分短按、长按与连续按，统一在一个输入模块里处理。'],
    [
        ('## 一、菜单数据结构',
         '```c\ntypedef struct {\n    const char **items;\n    uint8_t count;\n    uint8_t cursor;\n    int parent;\n} Menu;\n```\n\n'
         '每层菜单只存标题数组与父节点索引。进入子菜单时压栈，返回时出栈；不要在每个界面里写一份按键判断。\n\n'
         + FIG_MENU_TREE + '\n\n'
         '这样做的好处在加功能时才体现出来：**加一个菜单项只改数据表，不用再写一份按键判断。**界面越多，省下的重复代码越多。\n\n'
         '核心数据结构其实很小：\n\n'
         '```c\n'
         'typedef struct {\n'
         '    const char *title;\n'
         '    uint8_t     child_first;   // 子项在表里的起始下标\n'
         '    uint8_t     child_count;\n'
         '    void      (*action)(void); // 叶子节点才有\n'
         '} menu_item_t;\n'
         '\n'
         'uint8_t path[8];      // 当前路径，进入压栈、BACK 出栈\n'
         'uint8_t depth;\n'
         '```\n\n'
         '四个事件走完全部逻辑：`UP/DOWN` 改当前层的选中下标，`ENTER` 压栈进子菜单（或者在叶子上执行 action），`BACK` 出栈。整个菜单引擎不到一百行，而且**和具体有哪些菜单完全解耦**。\n\n'
         '> [!TIP] 菜单表放 const，省 RAM\n'
         '> 菜单结构在运行时不会变，加 `const` 之后整张表留在 Flash 里，只有 `path` 和 `depth` 占 RAM。'
         '> 小 MCU 上这个差别很实在——几十个菜单项的表轻松上千字节。'),
        ('## 二、输入事件化',
         '按键模块输出三类事件：`KEY_UP`、`KEY_DOWN`、`KEY_ENTER`、`KEY_BACK`，并额外输出短按/长按标记。\n\n'
         '长按加速滚动、短按确认，这些规则放在输入模块，菜单逻辑只消费事件。'),
        ('## 三、刷新策略',
         '| 变化 | 刷新方式 |\n| --- | --- |\n'
         '| 光标移动 | 只重绘两行 |\n'
         '| 数值变化 | 重绘数值区域 |\n'
         '| 进入/退出菜单 | 全屏重绘 |\n\n'
         '全屏重绘在 128×64 单色屏上代价不小，尤其走软件 I2C 时。用脏标记记录需要刷新的区域。\n\n'
         '代价有多大，算一下就知道：\n\n'
         '```text\n'
         '128×64 单色 = 1024 字节显存\n'
         '软件 I2C 按 100 kHz 算，每字节 9 个时钟（8 位 + ACK）\n'
         '1024 × 9 / 100k ≈ 92 ms —— 一秒钟连 11 帧都刷不到\n'
         '```\n\n'
         '所以**全屏重绘只能用在切换界面时**，日常的光标移动、数值更新必须只重绘那一小块。只刷两行 16×128 的区域就是 256 字节，约 23 ms，手感立刻不一样。\n\n'
         '把 I2C 提到 400 kHz 还能再快四倍，但软件模拟很难稳定跑到那个速度——**这也是显示刷新值得用硬件 I2C 甚至 SPI 的原因**，OLED 走 SPI 时刷全屏只要几毫秒。\n\n'
         '> [!TIP] 脏标记按区域而不是按像素\n'
         '> 维护一个「哪几行需要重画」的位图就够了，不用精细到像素。粒度太细时，计算该刷哪些像素的开销反而超过了多刷几行的开销。'),
        ('## 四、可测试性',
         '把菜单逻辑与显示驱动分离：菜单状态可以在 PC 上用假屏幕跑单测，显示驱动只负责把「要显示的文本」画出来。\n\n'
         '> [!TIP] 先做纯文本模拟\n> 在串口上打印菜单状态树，确认层级与返回逻辑正确，再接OLED。'),
    ],
    fig(
        [(25, 68, 130, 46, '按键', '短按 / 长按', 'b1'),
         (185, 68, 130, 46, '输入模块', '产出事件', 'b2'),
         (345, 68, 130, 46, '菜单状态机', '层级 / 光标', 'b3'),
         (505, 68, 120, 46, '脏区域', '局部刷新', 'b5'),
         (655, 68, 80, 46, 'OLED', '显示', 'b1')],
        [(155, 91, 185, 91, 'l'), (315, 91, 345, 91, 'l'),
         (475, 91, 505, 91, 'l'), (625, 91, 655, 91, 'l')],
        '图 1：按键事件驱动菜单状态机，再由脏区域决定刷新范围',
        head='菜单逻辑与显示驱动要分开',
        foot='状态树 · 事件化输入 · 脏区域刷新，是三个关键设计'),
    ('返回逻辑要统一',
     ['所有子菜单共享一个返回事件处理，不要每个界面各写一份。',
      '根菜单再按返回可以忽略或进入休眠，行为要一致。',
      '光标越界要回绕或停住，二选一，不要有时回绕有时停住。'],
     ('显示慢先看刷新范围', 'OLED 卡顿通常不是屏幕问题，而是每轮都在全屏重绘。')),
    ['每个菜单页面各写一份按键判断', '按键不区分短按长按', '每轮全屏重绘',
     '菜单状态与显示代码耦合', '光标越界未处理'],
    [('菜单为什么要建成状态树？',
      '用当前层级、光标和父节点表达位置，进入/返回逻辑统一，不用在每个页面重复写按键判断。'),
     ('按键事件化有什么好处？',
      '短按/长按/连按规则集中在输入模块，菜单逻辑只消费语义事件，便于测试与复用。'),
     ('为什么要做局部刷新？',
      '全屏重绘在软件 I2C 或 SPI 上开销明显；只刷新变化的区域能显著降低总线压力。'),
     ('如何测试菜单逻辑？',
      '把菜单状态机与显示驱动分离，用假屏幕或串口打印状态树，在 PC 上先验证层级和返回逻辑。')],
)

write(
    'project/motor-pid', '进阶', ['项目', '电机', 'PID', 'PWM', '编码器'],
    '电机闭环控制：PWM 驱动、编码器测速、PID 参数整定，以及采样周期与限幅这些决定实际效果的关键细节。',
    '电机控制与 PID 小车',
    ['闭环 = 给定值 - 测量值 → PID → PWM 输出；方向、限幅与积分饱和都要显式处理。',
     'PID 的采样周期必须固定，不然微分项会被噪声和抖动放大。',
     '先做开环 PWM 确认硬件，再加测速，最后才上闭环。'],
    [
        ('## 一、先验证硬件',
         '单独给 PWM 看电机是否转、转速是否与占空比大致成正比；确认 H 桥方向引脚逻辑；量电流确认驱动能力。\n\n'
         '> [!CAUTION] 先限流再调速度\n> 电机堵转电流远大于运行电流。调试时电源设限流，避免烧驱动。'),
        ('## 二、测速与滤波',
         '编码器或霍尔传感器输出脉冲，用输入捕获或外部中断计数。单位时间脉冲数换算成转速。\n\n'
         '低速时抖动明显，可用中值滤波；高速时计数溢出要及时清零。测速周期与 PID 周期保持一致。'),
        ('## 三、PID 实现要点',
         '```c\nerr = target - measured;\nintegral += err;\nif (integral > I_MAX) integral = I_MAX;   // 抗积分饱和\nderiv = (err - last_err) / DT;\nout = KP*err + KI*integral + KD*deriv;\nif (out > OUT_MAX) out = OUT_MAX;\nif (out < -OUT_MAX) out = -OUT_MAX;\n```\n\n'
         '三个细节：积分限幅、输出限幅、固定采样周期。缺任何一个，实车上都会表现为抖动或超调。\n\n'
         + FIG_PID_STEP + '\n\n'
         '三项各治一个毛病，看阶跃响应最直观：\n\n'
         '- **P 管「现在差多少」。** 只用 P 一定留一截**稳态误差**：误差变小，输出也跟着变小，最后停在一个「推不动但也降不下去」的平衡点。\n'
         '- **I 管「一直差着没补上」。** 它把误差累加起来，只要还有误差就持续加大输出，直到误差归零。代价是累积有惯性，容易**超调**。\n'
         '- **D 管「正在冲过头」。** 它看误差变化的快慢，在接近目标时提前减力，把超调压下去。\n\n'
         '**积分限幅**为什么必须有：执行器饱和时（比如 PWM 已经 100%）误差消不掉，积分项会一直累加到一个巨大的值；等到目标终于达到，这个巨大的积分还要反向消耗很久，表现为严重的过冲和长时间回不来。这叫积分饱和（windup），做法是积分项一旦超过限值就不再累加。\n\n'
         '**固定采样周期**同样是硬要求：积分和微分里都隐含了时间。'
         '如果 PID 跑在主循环里、周期忽快忽慢，等于参数在不停地变——调好的参数换个工况就不对了。'
         '正确做法是放在定时器中断里，周期严格固定。'),
        ('## 四、整定顺序',
         '1. 只用 P：从小往大调，直到有轻微振荡；\n'
         '2. 加 I：消除稳态误差，注意积分饱和；\n'
         '3. 加 D：抑制超调，噪声大时先滤波；\n'
         '4. 用阶跃响应验证：超调、调节时间、稳态误差。\n\n'
         '> [!TIP] 记录数据再调参\n> 把目标与实际转速通过串口发到 PC 画图，比凭肉眼“看车走直不直”高效得多。\n\n'
         '整定前先确认两件事，否则调什么都是白费：**采样周期固定**（放在定时器中断里，不要放主循环），**执行器没饱和**（PWM 没有长时间顶在 0% 或 100%）。很多「怎么调都抖」其实是这两条没满足。\n\n'
         '有了曲线，看形状就知道该动哪个参数：\n\n'
         '| 曲线形状 | 该动哪个 |\n| --- | --- |\n'
         '| 升得慢、最后差一截 | P 太小，或者缺 I |\n'
         '| 冲过头又荡回来好几次 | P 太大，或者 I 太强 |\n'
         '| 高频小幅抖动停不下来 | P 太大，或者 D 把噪声放大了 |\n'
         '| 响应正常但恢复很慢 | I 太小 |\n\n'
         '> [!WARNING] 一组参数只对一种工况有效\n'
         '> 空载调好的参数，带上负载往往就超调。换负载、换电压、甚至换一批电机都可能要重调。所以记录参数时一定要连工况一起记——「Kp=2.0」没有意义，「空载 12 V 时 Kp=2.0」才有。'),
    ],
    fig(
        [(25, 68, 130, 46, '目标速度', '给定值', 'b1'),
         (185, 68, 130, 46, 'PID 计算', 'P + I + D', 'b2'),
         (345, 68, 130, 46, 'PWM 输出', '限幅后驱动', 'b3'),
         (505, 68, 120, 46, '电机 + 编码器', '产生脉冲', 'b5'),
         (655, 68, 80, 46, '测速反馈', '回到误差', 'b1')],
        [(155, 91, 185, 91, 'l'), (315, 91, 345, 91, 'l'),
         (475, 91, 505, 91, 'l'), (625, 91, 655, 91, 'l')],
        '图 1：闭环控制的信号流，反馈通道决定上限',
        head='先开环验证硬件，再闭环调参数',
        foot='固定 DT · 积分限幅 · 输出限幅，是 PID 三大工程细节'),
    ('PID 不是万能的',
     ['机械摩擦与死区会造成低速爬不动，需要死区补偿。',
      '采样周期不稳定时，微分项会把抖动放大成尖峰。',
      '差速小车的两个轮子要分别闭环，再在上层做航向控制。'],
     ('先画阶跃响应', '超调量与调节时间是判断参数好坏的客观依据。')),
    ['不限制电流直接调电机', '积分无限累积导致饱和', '采样周期随主循环波动',
     '编码器计数在中断里做复杂滤波', '只凭肉眼调 PID 参数'],
    [('电机闭环控制的信号流是什么？',
      '目标速度与实际测速求误差，经 PID 计算后输出限幅 PWM，驱动电机并由编码器反馈测速。'),
     ('PID 实现中必须处理的三个工程细节是什么？',
      '固定采样周期 DT、积分限幅（抗饱和）、输出限幅；否则容易抖动或超调。'),
     ('为什么调试电源要设限流？',
      '电机堵转电流远大于正常运行电流，限流能避免调试过程中烧毁驱动器。'),
     ('PID 整定的推荐顺序是什么？',
      '先调 P 到轻微振荡，再加 I 消除稳态误差并防饱和，最后加 D 抑制超调，并用阶跃响应验证。')],
)

write(
    'advanced/memory', '深入', ['STM32', '内存', '栈', '堆', '链接脚本'],
    '嵌入式内存布局深入：链接脚本中的段、栈与堆如何分配、栈溢出怎么发现，以及 Swift 式“动态分配”为什么危险。',
    '内存、栈与堆优化',
    ['固件内存分 Flash 与 RAM：代码与常量在 Flash，全局变量、栈、堆在 RAM。',
     '栈溢出通常表现为随机 HardFault；用填充模式与高水位标记能提前发现。',
     '小 RAM 设备上优先静态分配，堆碎片化比桌面程序更致命。'],
    [
        ('## 一、看懂 map 文件',
         '链接器生成的 `.map` 文件列出每个符号的地址与大小。重点关注：\n\n'
         '- `text`：代码与常量；\n'
         '- `data`：已初始化全局变量（上电从 Flash 拷贝到 RAM）；\n'
         '- `bss`：未初始化全局变量；\n'
         '- 栈与堆的起始地址与大小。\n\n'
         'RAM 占用 = `data + bss + stack + heap`。只看编译输出的“RAM 占用”容易漏算栈。'),
        ('## 二、栈的两个风险',
         '- **深度**：中断嵌套与递归调用会叠加栈帧。FreeRTOS 每个任务还有自己的栈。\n'
         '- **大对象**：局部大数组、大结构体直接放栈上，几十 KB 就能打爆默认栈。\n\n'
         '第二条尤其隐蔽，因为它和调用路径有关：\n\n'
         '```c\n'
         'void parse_frame(void) {\n'
         '    uint8_t tmp[2048];        // 一进来就吃掉 2 KB 栈\n'
         '    ...\n'
         '}\n'
         '```\n\n'
         '平时不走这条分支一切正常，某天走到了就崩。改法是把大缓冲改成 `static`（占用挪到 .bss，编译期就能在 map 文件里看见），或者由调用者传进来、多处复用同一块。\n\n'
         '排查方法：启动时把栈区填充固定值，运行一段时间后检查还有多少未被改写的区域，估算栈高水位。\n\n'
         + FIG_RAM_LAYOUT + '\n\n'
         '图中间那块空闲区是**堆和栈共用**的：堆从下往上长，栈从上往下长，谁也不知道对方还剩多少。撞上的时候**不会报错**，只会把对方的数据改掉。\n\n'
         '所以现象总是很离奇：某个和当前代码毫无关系的全局变量自己变了值；或者函数返回后跑飞（返回地址被堆里的数据覆盖）。一旦出现「只有走到某条很深的调用路径时才出问题」，就该怀疑这里。\n\n'
         '`.map` 文件只能告诉你 `.data` 和 `.bss` 的静态占用，**堆栈的动态部分必须自己量**。填充法最实用：\n\n'
         '```c\n'
         '// 启动时把栈区填成 0xAA，跑一段时间后数还剩多少个 0xAA\n'
         'extern uint32_t _sstack, _estack;\n'
         'for (uint32_t *p = &_sstack; p < &_estack - 64; p++) *p = 0xAAAAAAAA;\n'
         '```\n\n'
         '跑过最复杂的那条路径（通常是中断嵌套 + 最深的函数调用）之后再看，就知道实际用掉了多少、还剩多少余量。**余量低于 25% 就该加栈或者减少局部大对象了。**\n\n'
         '> [!TIP] 小 MCU 上尽量别用 malloc\n'
         '> 不是因为慢，而是因为**碎片化无法回收**：反复分配释放不同大小的块之后，总空闲字节数够、却找不出一块连续的，分配就失败了。'
         '> 用静态数组或固定大小的内存池，占用一眼可见，也不会在运行几天后突然分配失败。'),
        ('## 三、堆与碎片',
         '`malloc/free` 反复分配不同大小块会产生碎片：总空闲空间够，但连续空间不够。\n\n'
         '对策：\n\n'
         '- 固定大小对象用内存池；\n'
         '- 单次分配的生命周期明确，谁分配谁释放；\n'
         '- 中断里禁止动态分配；\n'
         '- 需要频繁变长缓冲时改用环形缓冲。'),
        ('## 四、常量也要放对地方',
         '大表、字库、图片数据默认可能进 RAM。用 `const` 明确放进 Flash，访问会慢一些但省 RAM。\n\n'
         '> [!TIP] 用 map 文件验收\n> 每次加功能后对比 map 文件，确认 RAM 增长符合预期，比等到现场复位再查省事得多。'),
    ],
    fig(
        [(25, 68, 140, 46, 'Flash', '代码 / const', 'b1'),
         (195, 68, 140, 46, 'data / bss', '全局变量', 'b2'),
         (365, 68, 140, 46, '栈', '调用 / 中断', 'b3'),
         (535, 68, 100, 46, '堆', 'malloc', 'b5'),
         (660, 68, 75, 46, 'map 文件', '验收', 'b1')],
        [(165, 91, 195, 91, 'l'), (335, 91, 365, 91, 'l'),
         (505, 91, 535, 91, 'l'), (635, 91, 660, 91, 'l')],
        '图 1：从链接脚本到 map 文件，内存问题必须靠数据定位',
        head='RAM 不是“够用就行”，要算出最坏情况',
        foot='栈高水位 · 堆碎片 · map 文件对比，是三个实用手段'),
    ('编译输出不等于全部 RAM',
     ['编译信息里的 RAM 占用通常只算 data+bss，不含栈和堆。',
      'FreeRTOS 任务栈是运行时从堆里分配的，配置不足会在任务切换时崩溃。',
      '局部变量与编译器优化有关，-O0 与 -Os 的栈使用差异可能很大。'],
     ('大数组先改 static', '把大局部数组改成 static 或全局，能立刻降低栈压力，但要考虑并发可重入性。')),
    ['局部开几 KB 大数组', '中断里 malloc', '忽略 map 文件里的栈地址',
     '大常量表没加 const', 'FreeRTOS 任务栈照抄例程'],
    [('嵌入式固件的 RAM 占用包含哪些部分？',
      'data、bss、栈与堆；编译输出常只给 data+bss，栈和堆要单独估算。'),
     ('栈溢出通常怎么发现？',
      '启动时填充栈区固定模式，运行后检查未改写区域估算高水位；随机 HardFault 也是常见信号。'),
     ('为什么小 RAM 设备要少用 malloc？',
      '反复分配不同大小会碎片化，总空闲空间够也可能分配失败；中断里分配尤其危险。'),
     ('为什么大常量表要加 const？',
      'const 数据通常放 Flash，能显著降低 RAM 占用，代价是访问速度略慢。')],
)

write(
    'advanced/reliability', '深入', ['实时性', 'EMC', '可靠性', '看门狗', '现场问题'],
    '从能跑到稳定跑：最坏响应时间、中断延迟、EMC 布局要点与看门狗策略，以及现场问题怎么留下可分析的证据。',
    '实时性、EMC 与可靠性',
    ['实时性看的是**最坏响应时间**，不是平均速度；平均值漂亮但偶发卡顿的系统仍不可用。',
     'EMC 问题大多来自布局、走线与未处理的悬空引脚，软件只能缓解不能根治。',
     '现场问题必须留下证据：时间戳、事件序号、版本与关键寄存器快照。'],
    [
        ('## 一、最坏响应时间',
         '一个任务的响应时间 = 等待高优先级任务 + 自身执行 + 中断打扰。要测最坏值，而不是看平均。\n\n'
         '测量方法：在任务开始翻转一个 GPIO，结束时翻转回来，用逻辑分析仪统计脉宽的最大值。\n\n'
         '优化方向：缩短高优先级任务、把长计算拆成状态机、把搬运工作交给 DMA。\n\n'
         + FIG_WORST_CASE + '\n\n'
         '最坏响应时间不等于「这段代码跑多久」。它是四段相加，而**多数人只估了第四段**：\n\n'
         '| 段 | 典型量级 | 怎么减小 |\n| --- | --- | --- |\n'
         '| ① 关中断期间 | 几微秒到几百微秒 | 临界区只包住真正不可打断的几行 |\n'
         '| ② 更高优先级中断 | 取决于有几个、各多长 | 清点优先级，别把不急的事放高优先级 |\n'
         '| ③ 进出中断开销 | 十几个时钟周期 | 基本动不了，知道有这一项即可 |\n'
         '| ④ 自己的处理时间 | 大家都会估的那段 | 拆状态机、搬运交 DMA |\n\n'
         '前三段看不见，却经常加起来比第四段还长。这就是为什么「代码明明只要 50 µs，实测延迟却有 300 µs」。\n\n'
         '> [!IMPORTANT] 要统计最大值，不是平均值\n'
         '> 在中断入口翻转一个空闲 GPIO、出口翻转回来，用逻辑分析仪跑够长时间，看**脉宽的最大值**。平均值在这里没有意义——实时性出问题的永远是那个最坏的尾巴，'
         '> 而它可能几万次里才出现一次。'),
        ('## 二、中断延迟的来源',
         '- 关中断的临界区过长；\n'
         '- 高优先级中断本身的耗时；\n'
         '- 总线竞争（DMA 与 CPU 同时访问内存）；\n'
         '- Flash 等待周期与缓存未命中。\n\n'
         '> [!NOTE] RTOS 不自动保证实时\n> 调度策略只是工具。优先级设置不合理、临界区太长，RTOS 系统照样会错过时限。'),
        ('## 三、EMC 布局要点',
         '- 每个电源引脚就近放 0.1 uF 去耦，回流路径短；\n'
         '- 晶振靠近芯片，下面不走其他信号；\n'
         '- 未用 GPIO 设为模拟输入或明确上下拉；\n'
         '- 长线串小电阻、加施密特触发或共模电感；\n'
         '- 电机、继电器等感性负载加续流与吸收。'),
        ('## 四、看门狗的正确姿势',
         '看门狗不是“卡住就复位”的保险丝，而是系统健康证明。\n\n'
         '- 多任务系统用签到表：关键任务都报告过才喂狗；\n'
         '- 喂狗前检查 Critical 变量与通信心跳；\n'
         '- 复位后记录原因与现场快照到备份寄存器，便于事后分析。'),
    ],
    fig(
        [(25, 68, 135, 46, '任务就绪', '事件触发', 'b1'),
         (190, 68, 135, 46, '等待调度', '高优先级占用', 'b2'),
         (355, 68, 135, 46, '执行', '中断打扰', 'b3'),
         (520, 68, 110, 46, '完成', 'GPIO 打点', 'b5'),
         (655, 68, 80, 46, '最坏值', '逻辑分析仪', 'b1')],
        [(160, 91, 190, 91, 'l'), (325, 91, 355, 91, 'l'),
         (490, 91, 520, 91, 'l'), (630, 91, 655, 91, 'l')],
        '图 1：用 GPIO 打点测量最坏响应时间，平均值不能说明实时性',
        head='可靠性是设计出来的，不是测出来的',
        foot='最坏响应时间 · EMC 布局 · 看门狗签到 · 现场证据'),
    ('软件解决不了所有硬件问题',
     ['未加去耦或回流路径不合理造成的复位，改代码通常无效。',
      '悬空输入会因噪声反复翻转，既增加功耗又干扰状态机。',
      '现场证据要包含固件版本、复位原因、事件序号与关键变量快照。'],
     ('看门狗是健康证明', '只有在确认关键任务都正常完成后才喂狗，否则看门狗只是在掩盖故障。')),
    ['只看平均响应时间', '临界区里做长操作', '未用 GPIO 悬空',
     '晶振下方走信号线', '主循环无脑喂狗且不记录复位原因'],
    [('实时性为什么看最坏响应时间而不是平均值？',
      '偶发卡顿就可能导致控制失稳或通信超时，平均值无法反映这类风险。'),
     ('如何测量任务的最坏响应时间？',
      '任务开始时翻转 GPIO、结束时翻转回来，用逻辑分析仪统计脉宽最大值。'),
     ('EMC 布局有哪些基本要点？',
      '电源就近去耦、缩短回流路径、晶振靠近芯片、未用引脚明确状态、长线串阻与感性负载吸收。'),
     ('为什么多任务系统不能无脑喂狗？',
      '某个任务卡住时主循环仍可能喂狗，掩盖故障；应让关键任务签到后再喂狗，并记录复位原因。')],
)

print('tools + project + advanced done')
