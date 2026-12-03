#!/usr/bin/env python3
"""电路原理图 SVG 生成器：只使用 CSS 类着色，不写死颜色。

用法：from circuit import Schem
      s = Schem(); s.vcc(100, 30); s.res_v(100, 40, 80, 'R1 1k')
      svg = s.render('图 1：LED 限流电路')
"""
import math

VB = (0, 0, 760, 230)


class Schem:
    def __init__(self, vb=VB):
        self.vb = vb
        self.items = []

    def add(self, svg):
        self.items.append(svg)
        return self

    def wire(self, x1, y1, x2, y2, cls='c-w'):
        return self.add('<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s"/>'
                        % (cls, n(x1), n(y1), n(x2), n(y2)))

    def dot(self, x, y):
        return self.add('<circle class="c-dot" cx="%s" cy="%s" r="3.2"/>' % (n(x), n(y)))

    def text(self, x, y, s, cls='ts', anchor='middle'):
        return self.add('<text class="%s" x="%s" y="%s" text-anchor="%s">%s</text>'
                        % (cls, n(x), n(y), anchor, esc(s)))

    def vcc(self, x, y, label='VCC'):
        self.wire(x, y, x, y - 16)
        self.text(x, y - 20, label, 'c-val')
        return self

    def gnd(self, x, y, label='GND'):
        self.wire(x, y, x, y + 12)
        for w, off in ((22, 12), (14, 17), (6, 22)):
            self.wire(x - w / 2, y + off, x + w / 2, y + off)
        if label:
            self.text(x, y + 36, label, 'c-val')
        return self

    def res_h(self, x1, x2, y, label='', cls='c-sym'):
        lead = 12
        self.wire(x1, y, x1 + lead, y)
        self.wire(x2 - lead, y, x2, y)
        pts = []
        steps = 8
        for i in range(steps + 1):
            px = x1 + lead + (x2 - x1 - 2 * lead) * i / steps
            py = y + (6 if i % 2 else -6)
            pts.append('%s %s' % (n(px), n(py)))
        self.add('<path class="%s" d="M %s"/>' % (cls, ' L '.join(pts)))
        if label:
            self.text((x1 + x2) / 2, y - 14, label, 'c-val')
        return self

    def res_v(self, x, y1, y2, label='', cls='c-sym'):
        lead = 12
        self.wire(x, y1, x, y1 + lead)
        self.wire(x, y2 - lead, x, y2)
        pts = []
        steps = 8
        for i in range(steps + 1):
            py = y1 + lead + (y2 - y1 - 2 * lead) * i / steps
            px = x + (6 if i % 2 else -6)
            pts.append('%s %s' % (n(px), n(py)))
        self.add('<path class="%s" d="M %s"/>' % (cls, ' L '.join(pts)))
        if label:
            self.text(x + 34, (y1 + y2) / 2, label, 'c-val', 'start')
        return self

    def cap_v(self, x, y1, y2, label=''):
        mid = (y1 + y2) / 2
        self.wire(x, y1, x, mid - 6)
        self.wire(x, mid + 6, x, y2)
        self.wire(x - 12, mid - 6, x + 12, mid - 6)
        self.wire(x - 12, mid + 6, x + 12, mid + 6)
        if label:
            self.text(x + 26, mid, label, 'c-val', 'start')
        return self

    def led_v(self, x, y1, y2, label='LED', color='c-sym'):
        """二极管三角形指向阴极横线，电流由上到下。"""
        mid = (y1 + y2) / 2
        self.wire(x, y1, x, mid - 12)
        self.add('<path class="%s" d="M %s %s L %s %s L %s %s Z"/>'
                 % (color, n(x - 10), n(mid - 12), n(x + 10), n(mid - 12), n(x), n(mid + 2)))
        self.wire(x - 12, mid + 4, x + 12, mid + 4)
        self.wire(x, mid + 4, x, y2)
        self.wire(x + 14, mid - 14, x + 26, mid - 24)
        self.wire(x + 19, mid - 14, x + 31, mid - 24)
        if label:
            self.text(x + 34, mid - 6, label, 'c-val', 'start')
        return self

    def diode_v(self, x, y1, y2, label='D1'):
        self.led_v(x, y1, y2, label, 'c-sym')

    def diode_up(self, x, y1, y2, label=''):
        """阴极在上（接 VCC）的续流二极管。"""
        mid = (y1 + y2) / 2
        self.wire(x, y1, x, mid - 6)
        self.add('<path class="c-sym" d="M %s %s L %s %s L %s %s Z"/>'
                 % (n(x - 10), n(mid + 8), n(x + 10), n(mid + 8), n(x), n(mid - 8)))
        self.wire(x - 12, mid - 10, x + 12, mid - 10)
        self.wire(x, mid + 8, x, y2)
        if label:
            self.text(x + 24, mid, label, 'c-val', 'start')
        return self

    def sw_h(self, x1, x2, y, label=''):
        self.wire(x1, y, x1 + 10, y)
        self.wire(x2 - 10, y, x2, y)
        self.dot(x1 + 10, y)
        self.dot(x2 - 10, y)
        self.wire(x1 + 10, y, x2 - 18, y - 14)
        if label:
            self.text((x1 + x2) / 2, y - 22, label, 'c-val')
        return self

    def crystal(self, x1, x2, y, label=''):
        mid = (x1 + x2) / 2
        self.wire(x1, y, mid - 16, y)
        self.wire(mid + 16, y, x2, y)
        self.wire(mid - 16, y - 10, mid - 16, y + 10)
        self.wire(mid + 16, y - 10, mid + 16, y + 10)
        self.add('<rect class="c-sym" x="%s" y="%s" width="32" height="18" rx="3"/>'
                 % (n(mid - 16), n(y - 9)))
        if label:
            self.text(mid, y - 22, label, 'c-val')
        return self

    def nmos(self, x, y, label='Q1'):
        """简化的 NMOS：左边栅极，右边漏源沟道。"""
        self.wire(x - 22, y, x - 8, y)
        self.wire(x - 8, y - 26, x - 8, y + 26)
        self.wire(x + 4, y - 26, x + 4, y + 26)
        self.wire(x + 4, y - 26, x + 22, y - 26)
        self.wire(x + 4, y + 26, x + 22, y + 26)
        self.text(x + 22, y - 34, 'D', 'c-val')
        self.text(x + 22, y + 40, 'S', 'c-val')
        self.text(x - 26, y - 34, 'G', 'c-val')
        if label:
            self.text(x - 26, y + 40, label, 'c-val', 'start')
        return self

    def ic(self, x, y, w, h, title, pins=()):
        self.add('<rect class="c-ic" x="%s" y="%s" width="%s" height="%s" rx="8"/>'
                 % (n(x), n(y), n(w), n(h)))
        self.text(x + w / 2, y + 22, title, 'c-title')
        for i, (side, name) in enumerate(pins):
            py = y + 44 + i * 20
            if side == 'L':
                self.wire(x - 20, py, x, py)
                self.text(x + 8, py + 4, name, 'c-val', 'start')
            else:
                self.wire(x + w, py, x + w + 20, py)
                self.text(x + w - 8, py + 4, name, 'c-val', 'end')
        return self

    def note(self, x, y, s, cls='ts'):
        return self.text(x, y, s, cls)

    def render(self, caption, head='', foot=''):
        vb = self.vb
        out = ['<figure class="fig">',
               '<svg viewBox="%d %d %d %d" class="dg" role="img" aria-label="%s">' % (*vb, esc(caption))]
        if head:
            out.append('<text class="ts" x="380" y="22" text-anchor="middle">%s</text>' % head)
        out.extend(self.items)
        if foot:
            out.append('<rect class="bg" x="20" y="%d" width="720" height="22" rx="7"/>' % (vb[3] - 28))
            out.append('<text class="ts" x="380" y="%d" text-anchor="middle" dominant-baseline="middle">%s</text>'
                       % (vb[3] - 17, foot))
        out.append('</svg>')
        out.append('<figcaption>%s</figcaption>' % caption)
        out.append('</figure>')
        return '\n'.join(out)


def n(v):
    s = '%.1f' % v
    return s.rstrip('0').rstrip('.')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
