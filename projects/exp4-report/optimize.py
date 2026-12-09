# -*- coding: utf-8 -*-
"""精简《数字信号处理 实验四》报告：换流程图 + 压缩文字，另存新文件，不覆盖原件。"""
import os
import shutil
from docx import Document
from docx.shared import Cm

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"C:\Users\SKDD.I5-14600KF-SKDD\OneDrive\Documents\xwechat_files\wxid_mep1eyaj0jz332_e79e\msg\file\2026-11\实验4_杜城.docx"
FIG = os.path.join(HERE, "fig1_flow.png")
OUT_DOCX = os.path.join(HERE, "实验4_杜城_精简版.docx")

TEXT = {
    14: "IIR 滤波器的设计步骤：先把 Ap、As 和截止频率换算成数字频率；再选模拟原型，求出最小阶数 N 和 3dB 截止频率；"
        "然后用 buttap、cheb1ap 等求零极点，经频率变换和双线性变换得到 H(z) 的系数 b、a；最后用 freqz 校核，"
        "不满足就加阶数。本实验的分离任务改用 FIR 窗函数法实现，流程见图 1。",
    19: "图 1  IIR 滤波器设计流程",
    24: "图 2  原信号的波形与幅值谱",
    28: "图 3  两个滤波器的幅频特性（上：带通 100~200 Hz；下：高通 550~580 Hz）。"
        "带通 N=363、Wn=[0.11 0.19]、β=5.65；高通 N=242、Wn=0.565、β=5.65，阻带衰减都到 60 dB。",
    32: "图 4、图 5 已去掉 filter 输出前 N/2 点的暂态。",
    38: "带通输出 818 点、高通 879 点，正好是 1000 点减去各自的 ceil(N/2)（182 / 122）。"
        "原信号三个分量幅值 10、1、5，带通后 150 Hz 保留、其余压到 60 dB 以下，高通后 600 Hz 保留。",
    39: "关于频率轴：绘图时横轴用的是 (0:N-1)*fs/L，但 FFT 的分辨率是 fs/N，两者不一致，频率轴会被拉长 N/L 倍。"
        "带通支路 L=818，150 Hz 的峰显示在 188 Hz 左右；高通支路 L=879，600 Hz 显示在 698 Hz 附近。"
        "真实频率还是 150 Hz 和 600 Hz。",
    40: "关于镜像峰：fs=2000 Hz 时 1000 Hz 正好落在 fs/2 上，FFT 里只能落在 k=N/2，同时对应 +fs/2 和 -fs/2，"
        "所以谱图上是一根线加一个镜像峰。",
    42: "本次实验用 FIR 窗函数法把 30、150、600 Hz 三个分量分开。带通取 fcuts=[100 120 180 200]、mags=[0 1 0]，"
        "kaiserord 得 N=363、β=5.65，150 Hz 落在通带内，30 Hz 和 600 Hz 压到 60 dB 以下；"
        "高通取 fcuts=[550 580]、mags=[0 1]，得 N=242、Wn=0.565，600 Hz 保留。",
    43: "Kaiser 窗用 β 同时控制主瓣宽度和旁瓣衰减，β=5.65 对应约 60 dB，刚好卡住 As=60 dB 的指标，"
        "阶数比同指标的汉明窗省。过渡带越窄，需要的阶数越高，运算量和延迟也越大。",
    44: "两个要注意的地方：filter 是因果滤波，前 ceil(N/2) 点是暂态，必须去掉再做频谱；"
        "画频谱时频率轴要用 (0:N-1)*fs/N，否则频率会偏。",
    49: "（1）低通：fc 取在有用信号最高频率和噪声最低频率之间，保留低频、滤掉高频。"
        "比如要留 30 Hz、滤掉 150 Hz 和 600 Hz，fc 可以取 60~80 Hz。",
    50: "（2）高通：fc 取在噪声最高频率和有用信号最低频率之间。本实验留 600 Hz，过渡带取 550~580 Hz，"
        "fc 落在 580 Hz 附近。",
    51: "（3）带通：fL 取在下方干扰最高频率和有用频段下边界之间，fH 取在有用频段上边界和上方干扰最低频率之间。"
        "本实验留 150 Hz，过渡带是 100~120 Hz 和 180~200 Hz。",
    52: "（4）截止频率不能正好取在有用信号上（会掉 3 dB），也不能取在噪声上（抑制不够），"
        "一般放在两者中间，留 10%~20% 的保护带。",
}
DROP = [45, 46, 53, 54, 55]


def set_text(p, txt):
    if not p.runs:
        p.add_run(txt)
        return
    keep = p.runs[0]
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)
    keep.text = txt


def main():
    doc = Document(SRC)
    cell = doc.tables[0].rows[5].cells[0]
    ps = list(cell.paragraphs)
    print("原文段落", len(ps))

    # 1 换图1
    p18 = ps[18]
    for r in list(p18.runs):
        r._element.getparent().remove(r._element)
    p18.add_run().add_picture(FIG, width=Cm(13.6))

    # 2 改文字
    for i, txt in TEXT.items():
        set_text(ps[i], txt)

    # 3 删多余段落（从后往前）
    for i in sorted(DROP, reverse=True):
        el = ps[i]._element
        el.getparent().remove(el)

    doc.save(OUT_DOCX)
    print("已保存", OUT_DOCX, os.path.getsize(OUT_DOCX), "B")
    print("改后段落", len(Document(OUT_DOCX).tables[0].rows[5].cells[0].paragraphs))


if __name__ == "__main__":
    main()
