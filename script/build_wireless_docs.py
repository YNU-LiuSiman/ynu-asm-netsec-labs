# -*- coding: utf-8 -*-
"""
生成《无线网络安全》4 份完整实验报告 (.docx)
输出位置：task/顺便完成无线网络空间安全的作业/
"""
import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
OUT_DIR = os.path.join(ROOT, "task", "顺便完成无线网络空间安全的作业")
SHOT_DIR = os.path.join(ROOT, "screenshots", "wireless")


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="B8C4D4", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def style_run(run, font_zh="宋体", font_en="Times New Roman", size_pt=10.5, bold=False, color=None):
    run.font.name = font_en
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_zh)
    run.font.size = Pt(size_pt)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def create_base_doc(exp_title):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.2)
        sec.bottom_margin = Cm(2.2)
        sec.left_margin = Cm(2.4)
        sec.right_margin = Cm(2.4)

    # 学院抬头
    p_hdr = doc.add_paragraph()
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hdr.paragraph_format.space_before = Pt(0)
    p_hdr.paragraph_format.space_after = Pt(6)
    r = p_hdr.add_run("云南大学软件学院 实验报告")
    style_run(r, font_zh="黑体", size_pt=16, bold=True, color=(20, 48, 92))

    # 课程与学生信息表
    info_tbl = doc.add_table(rows=2, cols=6)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(info_tbl, color="8EA4C2", sz="6")
    rows_data = [
        [("课程", True), ("无线网络安全", False), ("学期", True), ("2026年秋季学期", False), ("任课教师", True), ("张云春", False)],
        [("专业", True), ("网络空间安全", False), ("学号", True), ("20241120161", False), ("姓名", True), ("廖川缘", False)],
    ]
    col_widths = [Cm(1.8), Cm(3.8), Cm(1.8), Cm(3.6), Cm(2.0), Cm(3.2)]
    for ri, rdata in enumerate(rows_data):
        for ci, (txt, is_lbl) in enumerate(rdata):
            cell = info_tbl.cell(ri, ci)
            cell.width = col_widths[ci]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            if is_lbl:
                set_cell_shading(cell, "EBF1F8")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(txt)
            style_run(run, font_zh="宋体", size_pt=10, bold=is_lbl)

    # 实验标题
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(12)
    p_t.paragraph_format.space_after = Pt(8)
    r_t = p_t.add_run(exp_title)
    style_run(r_t, font_zh="黑体", size_pt=14, bold=True, color=(20, 48, 92))
    return doc


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    style_run(r, font_zh="黑体", size_pt=12, bold=True, color=(20, 48, 92))
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    style_run(r, font_zh="黑体", size_pt=11, bold=True, color=(35, 70, 120))
    return p


def add_body(doc, text, bold_prefix=None, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.25
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        style_run(r0, font_zh="宋体", size_pt=10.5, bold=True)
    r = p.add_run(text)
    style_run(r, font_zh="宋体", size_pt=10.5, bold=False)
    return p


def add_code_block(doc, code_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="CBD5E1", sz="4")
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F5F7FA")
    set_cell_margins(cell, top=80, bottom=80, left=140, right=140)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(code_text)
    style_run(r, font_zh="宋体", font_en="Consolas", size_pt=9, bold=False, color=(30, 41, 59))
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(2)


def add_table(doc, headers, rows, col_widths_cm=None):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="B8C4D4", sz="4")
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        set_cell_shading(cell, "E3ECF7")
        set_cell_margins(cell, top=70, bottom=70, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[ci])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        style_run(r, font_zh="黑体", size_pt=9.5, bold=True, color=(20, 48, 92))
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            if ri % 2 == 1:
                set_cell_shading(cell, "F8FAFC")
            set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[ci])
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            style_run(r, font_zh="宋体", size_pt=9.5, bold=(ci == 0))
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(3)
    return tbl


def add_figure(doc, rel_path, caption, width_inches=5.8):
    full = os.path.join(SHOT_DIR, rel_path)
    assert os.path.exists(full), f"Missing screenshot: {full}"
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(full, width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    r = p_cap.add_run(caption)
    style_run(r, font_zh="宋体", size_pt=9.5, bold=True, color=(60, 75, 95))


def build_exp1():
    doc = create_base_doc("实验1  熟悉实验环境（无线基础设备的了解与认知）")

    add_h1(doc, "一、实验目的")
    add_body(doc, "1. 对无线基础设备进行认识和了解，掌握无线路由器、AP、无线网卡等核心设备的功能与参数配置；", indent=False)
    add_body(doc, "2. 通过搭建小型无线局域网（WLAN）的实验加深对无线组网流程与信道规划的理解；", indent=False)
    add_body(doc, "3. 对无线设备组网机制、IEEE 802.11 帧结构及无线网络协议栈进行深入理解。", indent=False)

    add_h1(doc, "二、实验内容")

    add_h2(doc, "1. 常见无线设备及其功能与特点")
    add_body(
        doc,
        "无线局域网的基础硬件设备主要包括无线路由器、无线接入点（AP）、无线网卡（STA 端）、无线网桥和无线控制器（AC）等。由于实体无线路由器当前未在身边，本实验在 SEED Ubuntu 20.04 虚拟机中加载 Linux 内核标准 802.11 无线射频仿真驱动 mac80211_hwsim，虚拟出具备完整物理层/MAC 层协议栈的无线网卡 wlan0（配置为 AP 模式，由 hostapd 驱动）与 wlan1（隔离至网络命名空间 sta1，配置为 Managed 客户端模式，由 wpa_supplicant 驱动），并利用虚拟射频监控接口 hwsim0 进行 802.11 帧级抓包分析（后续可按需补充实体路由器 Web 管理界面截图对照）。"
    )
    add_table(
        doc,
        ["无线设备类型", "核心功能", "主要特点与典型场景"],
        [
            ["无线路由器\n(Wireless Router)", "集路由转发、NAT、DHCP、防火墙与无线 AP 于一体", "家庭与小型办公首选；自带 2.4GHz/5GHz 双频全向天线，支持 Web 界面配置 SSID、信道、加密方式与访客网络。"],
            ["无线接入点\n(AP / Access Point)", "实现有线以太网与无线 802.11 信号之间的二层桥接", "分胖 AP（独立配置）与瘦 AP（Fit AP，由 AC 集中管控）；广泛用于高校教学楼、企业园区的大范围漫游覆盖。"],
            ["无线网卡\n(Wireless NIC)", "为终端（PC/手机/实验主机）提供无线收发能力", "支持 PCIe/M.2/USB 等接口及 Managed、AP、Monitor 等多种工作模式；Linux 下通过 nl80211/cfg80211 驱动框架管理，本实验使用 mac80211_hwsim 虚拟无线网卡完整复现其驱动与抓包特性。"],
            ["无线网桥\n(Wireless Bridge)", "实现两个远距离有线局域网之间的点对点无线互联", "常配合高增益定向天线使用，适用于跨楼宇或野外不便布线场景。"],
            ["无线控制器\n(AC)", "集中管理园区内大量瘦 AP 的信道、功率、安全与漫游策略", "具备自动射频调优、负载均衡与统一认证下发能力，是大型企业无线网核心。"],
        ],
        [3.2, 5.4, 7.6],
    )

    add_h2(doc, "2. 常见无线网络协议与核心概念含义及性能特征")
    add_table(
        doc,
        ["协议 / 概念", "含义与主要性能特征"],
        [
            ["1）CSMA/CD", "载波侦听多路访问/冲突检测（Carrier Sense Multiple Access with Collision Detection）。用于传统有线以太网：发送前监听信道，发送同时检测冲突，一旦发生冲突立即停止发送并广播阻塞信号，随后按二进制指数退避算法重传。"],
            ["2）CSMA/CA", "载波侦听多路访问/冲突避免（Carrier Sense Multiple Access with Collision Avoidance）。用于 IEEE 802.11 无线网络：因无线电半双工特性和“隐藏终端”问题难以边发边检，故采用载波侦听（物理+虚拟 NAV）、帧间间隔（DIFS/SIFS）、随机退避计数及可选 RTS/CTS 预约机制尽量避免冲突，并通过 ACK 确认帧保证可靠传输。"],
            ["3）IEEE 802.11a", "1999 年发布，工作在 5 GHz 频段，采用 OFDM 调制技术，最高物理层速率 54 Mbps；信道干扰少、非重叠信道多，但高频段绕射与穿墙能力弱，覆盖半径相对较小，与 2.4 GHz 的 802.11b 不兼容。"],
            ["4）IEEE 802.11b", "1999 年发布，工作在 2.4 GHz ISM 频段，采用 DSSS/CCK 调制，最高速率 11 Mbps（向下支持 5.5/2/1 Mbps）；穿透能力强、覆盖广、成本低，但易受蓝牙、微波炉等同频设备干扰。"],
            ["5）IEEE 802.11g", "2003 年发布，工作在 2.4 GHz 频段，引入 OFDM 调制将最高速率提升至 54 Mbps，同时向下兼容 802.11b 设备，是早期无线路由器最普及的标准之一。"],
            ["6）AP (Access Point)", "无线接入点，是基础结构型无线局域网（BSS）的中心节点，周期性广播 Beacon 信标帧宣告 SSID、信道与安全能力，负责管理 STA 认证/关联并在无线与有线介质间转发数据帧。"],
            ["7）MAC address", "媒体访问控制地址，长度 48 bit（6 字节，通常表示为 6 组十六进制数，如 02:00:00:00:00:00）。前 24 bit 为 OUI（组织唯一标识符），后 24 bit 由厂商分配，用于在数据链路层唯一标识无线接口（在 802.11 中 AP 的 MAC 地址即 BSSID）。"],
            ["8）干扰半径与传输半径", "传输半径（Transmission Range）是指发射信号到达接收端时信噪比满足正确解调门限的最大通信距离；干扰半径（Interference Range）是指信号虽已弱到无法正确解码、但仍足以抬高底噪并破坏其他相邻链路正常接收的距离。通常干扰半径大于传输半径（约为传输半径的 1.5～2 倍），这也是无线网络产生同频干扰与隐藏终端问题的物理根源。"],
        ],
        [3.4, 12.8],
    )

    add_h2(doc, "3. 小型无线局域网拓扑结构、IP 规划与无线接口配置")
    add_body(
        doc,
        "本实验构建标准基础结构模式（Infrastructure BSS）小型无线局域网，由 1 台无线接入点（AP：wlan0）与 1 台无线终端（STA：位于独立网络命名空间 sta1 内的 wlan1）组成，并通过独立监控接口 hwsim0 旁路捕获完整 802.11 空中帧，网络拓扑与地址规划如下："
    )
    add_code_block(
        doc,
        "[无线接入点 AP: hostapd / wlan0]                [无线客户端 STA: netns sta1 / wlan1]\n"
        "  SSID : YNU-161-Lab1                              模式 : Managed (wpa_supplicant)\n"
        "  BSSID: 02:00:00:00:00:00  <=== 2.4GHz Ch.6 ===>  MAC  : 02:00:00:00:01:00\n"
        "  IP   : 192.168.161.1/24      (2437 MHz, 802.11g) IP   : 192.168.161.10/24\n"
        "                         |\n"
        "             [虚拟射频监控口 hwsim0] ---> tcpdump / Wireshark 802.11 帧解析"
    )
    add_table(
        doc,
        ["配置项", "AP 端 (wlan0)", "STA 端 (sta1 / wlan1)", "说明"],
        [
            ["工作模式", "Master (AP)", "Managed (Station)", "基础结构模式无线互联"],
            ["SSID / BSSID", "YNU-161-Lab1 / 02:00:00:00:00:00", "关联 YNU-161-Lab1", "唯一标识实验无线网络"],
            ["频段与信道", "2.4 GHz / Channel 6 (2437 MHz)", "自动扫描并锁定 Ch.6", "选用非重叠中心信道 6"],
            ["协议模式", "IEEE 802.11g (hw_mode=g)", "802.11g 兼容关联", "OFDM 调制，最高 54 Mbps"],
            ["IP 地址 / 掩码", "192.168.161.1 / 255.255.255.0", "192.168.161.10 / 255.255.255.0", "同网段三层互通验证"],
        ],
        [3.0, 4.6, 4.6, 4.0],
    )
    add_figure(doc, "exp1/01-wifi-interfaces.png", "图 1-1  mac80211_hwsim 虚拟无线接口及网络命名空间 sta1 配置截图")

    add_h2(doc, "4. 搭建无线局域网的具体步骤与连通性验证")
    add_body(doc, "步骤一：加载无线驱动与隔离接口。执行 sudo modprobe mac80211_hwsim radios=3 创建 3 块虚拟无线网卡，通过 nmcli 将 wlan0/wlan1 移出 NetworkManager 托管避免干扰，随后创建网络命名空间 sta1 并将 wlan1 对应的物理射频 phy1 移入其中，模拟物理隔离的无线客户端。", indent=False)
    add_body(doc, "步骤二：配置并启动无线 AP。编写 hostapd_exp1.conf，设置 interface=wlan0、driver=nl80211、ssid=YNU-161-Lab1、hw_mode=g、channel=6、beacon_int=100、auth_algs=1，启动 hostapd 并为 wlan0 分配网关 IP 192.168.161.1/24。", indent=False)
    add_body(doc, "步骤三：配置并关联无线 STA。编写 wpa_supplicant 配置文件指定目标 SSID 为 YNU-161-Lab1，在命名空间 sta1 内启动 wpa_supplicant 完成 802.11 扫描、认证与关联，为 wlan1 分配 IP 192.168.161.10/24。", indent=False)
    add_body(doc, "步骤四：链路与连通性验证。通过 iw dev wlan1 link 确认 STA 已成功关联至 02:00:00:00:00:00（SSID: YNU-161-Lab1，频率 2437 MHz），再通过 ping -c 3 192.168.161.1 验证三层通信 0% 丢包，结果如图 1-2 所示。", indent=False)
    add_figure(doc, "exp1/02-ap-sta-setup.png", "图 1-2  hostapd 无线 AP 参数配置、STA 关联状态及 Ping 连通性验证截图")

    add_h2(doc, "5. Beacon 报文捕获分析及频率段/信道设置注意事项")
    add_body(
        doc,
        "启动虚拟监控接口 hwsim0 后，利用 tcpdump 捕获无线空口数据包并保存为 exp1_beacon.pcap，在 Wireshark 中使用显示过滤器 wlan.fc.type_subtype == 0x08 筛选 IEEE 802.11 管理帧中的 Beacon（信标）帧，共捕获 70 个周期性信标帧（如图 1-3 所示）。展开 IEEE 802.11 wireless management 层可清晰观察到以下关键字段："
    )
    add_body(doc, "• Frame Control：Type=0（Management）、Subtype=8（Beacon），源地址与 BSSID 均为 02:00:00:00:00:00，目的地址为广播地址 ff:ff:ff:ff:ff:ff；", indent=False)
    add_body(doc, "• Fixed Parameters：包含 Timestamp（时间戳，用于同步 BSS 时钟）、Beacon Interval（0.102400 s，即 100 TU，每约 100 ms 广播一次）以及 Capability Information（标识 ESS 基础结构模式、隐私位等）；", indent=False)
    add_body(doc, "• Tagged Parameters：包含 SSID Parameter Set（YNU-161-Lab1）、Supported Rates（支持速率集）与 DS Parameter Set（Current Channel: 6，对应中心频率 2437 MHz）。", indent=False)
    add_figure(doc, "exp1/03-wireshark-beacon.png", "图 1-3  Wireshark 捕获 IEEE 802.11 Beacon 信标帧及核心字段解析截图")
    add_body(
        doc,
        "基于 Beacon 报文信息，在规划 Wi-Fi 频率段和信道时应重点注意：（1）在 2.4 GHz 频段仅存在 1、6、11 三个互不重叠信道，多 AP 部署时相邻 AP 应错开选用 1/6/11，严禁使用相邻重叠信道（如 3、4、8）造成严重邻频干扰；（2）部署前应先扫描周边 Beacon 帧统计各信道占用率与信号强度（RSSI），避开拥挤信道；（3）高密度或大带宽场景优先启用 5 GHz 频段（非重叠信道多、干扰小），并合理控制发射功率以减小小区间同频干扰。"
    )

    add_h1(doc, "三、思考题")

    add_h2(doc, "1. 常见无线网络设备及三种常见无线网络类型的特点对比")
    add_body(
        doc,
        "常见无线网络设备包括无线路由器、无线 AP、无线网卡、无线控制器（AC）、无线网桥、蓝牙/ZigBee 协调器及蜂窝基站等。按覆盖范围、组网架构与用途，常见的三种无线网络类型对比如下："
    )
    add_table(
        doc,
        ["对比维度", "WLAN（无线局域网，如 Wi-Fi）", "WPAN（无线个域网，如蓝牙/ZigBee）", "无线自组网（Ad-Hoc / Mesh）"],
        [
            ["网络拓扑", "星型基础结构拓扑（BSS/ESS），以 AP 为中心", "点对点、星型或微微网（Piconet）", "去中心化网状/多跳对等拓扑"],
            ["节点类型", "AP（接入点）+ STA（终端工作站）+ AC", "主节点/协调器 + 低功耗外设/传感器节点", "所有节点地位平等，兼具终端与路由转发能力"],
            ["主要功能", "提供中高速宽带无线局域接入与有线网桥接", "短距离（数米至十余米）低功耗外设互联与传感数据采集", "无固定基础设施条件下快速自组织多跳通信与容灾"],
            ["应用场景", "家庭、校园、企业办公、公共热点高速上网", "无线耳机、智能手表、智能家居传感控制", "应急救灾、野外作业、车联网与工业物联网"],
        ],
        [2.6, 4.5, 4.5, 4.6],
    )

    add_h2(doc, "2. 传统有线网络 OSI 七层协议栈自底向上各层功能与代表性协议")
    add_table(
        doc,
        ["层次（自底向上）", "主要功能", "代表性协议"],
        [
            ["1. 物理层 (Physical)", "定义传输介质电气/光学特性、编码调制与比特流透明传输", "IEEE 802.3 以太网物理标准、RS-232、光纤标准"],
            ["2. 数据链路层 (Data Link)", "成帧、物理寻址（MAC）、介质访问控制与差错检测", "Ethernet (CSMA/CD)、PPP、ARP、VLAN (802.1Q)"],
            ["3. 网络层 (Network)", "逻辑寻址（IP）、路由选择、分组转发与拥塞控制", "IPv4、IPv6、ICMP、OSPF、BGP"],
            ["4. 传输层 (Transport)", "端到端进程通信、端口复用、可靠传输或无连接高效传输", "TCP、UDP、SCTP"],
            ["5. 会话层 (Session)", "建立、维护与终止通信双方的会话状态及断点同步", "RPC、NetBIOS、PPTP"],
            ["6. 表示层 (Presentation)", "数据格式转换、字符编码、加解密与压缩解压缩", "TLS/SSL（常协同传输层）、ASN.1、MIME"],
            ["7. 应用层 (Application)", "直接面向用户应用进程提供网络服务接口", "HTTP/HTTPS、DNS、SMTP、FTP、SSH"],
        ],
        [3.6, 7.6, 5.0],
    )

    add_h2(doc, "3. 无线网络协议栈结构、各层功能及关键协议")
    add_body(
        doc,
        "无线局域网在网络层及以上与传统有线 TCP/IP 协议栈保持高度兼容（同样运行 IP、TCP/UDP、HTTP 等协议），其核心差异集中在最底层的物理层（PHY）与数据链路层 MAC 子层："
    )
    add_body(doc, "• 物理层（PHY，分 PLCP 汇聚子层与 PMD 介质相关子层）：负责无线射频频段（2.4GHz/5GHz/6GHz）的信道调制解调（DSSS、OFDM、OFDMA、MIMO）及空口物理帧前导码封装，关键协议包括 IEEE 802.11a/b/g/n/ac/ax；", indent=False)
    add_body(doc, "• 数据链路层 MAC 子层：采用 CSMA/CA 分布式协调功能（DCF）、RTS/CTS 预约、ACK 确认、分片重组及 Beacon/Probe/Auth/Assoc 管理帧机制，并集成 WPA2（CCMP-AES）/WPA3（SAE+PMF）安全子层；LLC 子层（IEEE 802.2）负责向上屏蔽有线与无线 MAC 差异；", indent=False)
    add_body(doc, "• 网络层、传输层与应用层：分别实现 IP 路由寻址（含移动 IP/DHCP）、TCP/UDP 端到端传输及各类上层应用服务。", indent=False)

    add_h2(doc, "4. 信道与非重叠信道的区别（结合 2.4GHz 频段分析）")
    add_body(
        doc,
        "信道（Channel）是将一段连续的无线电频谱按固定中心频率步长划分出的逻辑通信通道。在 2.4 GHz ISM 频段（2.400～2.4835 GHz）中，我国共开放 1～13 号信道，相邻信道的中心频率间隔仅为 5 MHz（如信道 1 中心频率为 2412 MHz，信道 2 为 2417 MHz，信道 6 为 2437 MHz，信道 11 为 2462 MHz），但单个 802.11b/g 信号实际占用的信道带宽约为 20～22 MHz。因此，相邻信道之间存在严重的频谱交叠（例如信道 1 与信道 2、3、4、5 均有重叠），同时使用会产生邻频干扰。只有当两个信道的中心频率间隔 ≥ 25 MHz（即信道号至少相差 5）时，其频谱才互不交叠，称为“非重叠信道”。在 2.4 GHz 频段中，典型互不重叠信道组合为 1、6、11（覆盖 2401–2423、2426–2448、2451–2473 MHz），能实现多 AP 并行通信而互不串扰。"
    )

    add_h2(doc, "5. 天线类型及两台同频同信道近距离设备的干扰分析")
    add_body(
        doc,
        "实验中使用的普通无线路由器/AP 采用的是全向天线（Omnidirectional Antenna），其在水平面 360° 范围内均匀辐射电磁波，适合室内多方向终端覆盖（而定向天线将能量集中于特定角度，主要用于远距离点对点桥接）。"
    )
    add_body(
        doc,
        "若两个不同的无线设备设置相同的信号频率和信道，且相互距离不超过 1 米，实验中必然产生显著干扰，原因有三点：（1）同频干扰（Co-Channel Interference）：两设备共享同一 20 MHz 频谱，物理层载波侦听（CSMA/CA）会迫使双方交替退避竞争信道，导致有效吞吐量大幅下降、延迟抖动增大；（2）近场高功率阻塞：相距不足 1 米时发射功率极强，容易使对方接收机前端低噪声放大器（LNA）进入非线性饱和区，引起信噪比恶化和丢包；（3）信标与管理帧叠加开销：两个 AP 同时在同一信道广播 Beacon 帧，进一步挤压有效数据空口时间。"
    )

    out_path = os.path.join(OUT_DIR, "实验1_无线基础设备的了解与认知_20241120161_廖川缘.docx")
    doc.save(out_path)
    print("Saved:", out_path)


def build_exp2():
    doc = create_base_doc("实验2  无线攻击")

    add_h1(doc, "一、实验目的")
    add_body(doc, "1. 在隔离受控的实验环境中对无线网络进行模拟攻击，理解无线介质开放性带来的安全隐患；", indent=False)
    add_body(doc, "2. 了解常见的无线网络攻击方式，本实验重点使用 tcpdump/tshark 与 Wireshark 工具捕获开放式无线网络中传输的明文 HTTP 用户名和登录凭据报文并进行深度协议分析；", indent=False)
    add_body(doc, "3. 对无线网络安全防护形成系统认识，严格遵守《中华人民共和国网络安全法》等相关法律法规，所有测试均限定在本地隔离虚拟网络中开展。", indent=False)

    add_h1(doc, "二、实验内容")

    add_h2(doc, "1. 选择的无线攻击模拟方式与实验环境部署")
    add_body(
        doc,
        "本实验选择“开放式无加密无线网络下的被动流量嗅探与明文凭据捕获”作为攻击模拟场景。由于无线电波在自由空间中广播传播，当无线热点未启用链路层加密（Open System）且上层应用使用明文 HTTP 协议时，处于信号覆盖范围内的任意监听节点均可通过监听模式被动截获空中数据帧，进而还原通信双方的敏感信息。"
    )
    add_body(doc, "实验环境与软件部署如下：", indent=False)
    add_table(
        doc,
        ["组件角色", "软硬件与网络配置", "作用说明"],
        [
            ["虚拟无线 AP (wlan0)", "hostapd 开放热点，SSID=YNU-161-OpenWiFi，信道 6，IP=192.168.161.1/24", "模拟公共场所未加密开放 Wi-Fi 热点"],
            ["测试 Web 登录服务", "Python HTTP 服务监听 192.168.161.1:8080，提供 /login 表单接口", "模拟未部署 HTTPS 的内部登录站点"],
            ["无线客户端 (sta1/wlan1)", "wpa_supplicant 关联开放热点，IP=192.168.161.10/24", "模拟普通用户接入 Wi-Fi 后通过 HTTP 提交账号密码"],
            ["嗅探与分析节点 (hwsim0)", "Linux tcpdump 捕获空口 802.11 帧保存为 .pcap，使用 tshark/Wireshark 分析", "模拟旁路监听主机进行报文嗅探与协议还原"],
        ],
        [3.6, 6.8, 5.8],
    )

    add_h2(doc, "2. 核心无线安全名词含义")
    add_table(
        doc,
        ["名词", "含义说明"],
        [
            ["1）认证 (Authentication)", "验证通信实体身份合法性的过程。在无线网络中包括 802.11 链路层开放/共享密钥认证，以及 WPA/WPA2/WPA3 中基于预共享密钥（PSK）、SAE 或 802.1X/EAP 服务器的双向身份鉴别。"],
            ["2）加密 (Encryption)", "利用密码算法和密钥将明文数据转换为密文的过程，用于保证无线空口数据的机密性，防止窃听者直接读取通信内容（如 AES-CCMP、GCMP）。"],
            ["3）WEP", "有线等效保密（Wired Equivalent Privacy），IEEE 802.11 最早的安全协议，采用 RC4 流密码与 24-bit 短 IV。因 IV 易重复、密钥静态共享及 CRC-32 完整性校验存在严重缺陷，现已彻底淘汰。"],
            ["4）WPA / WPA2", "Wi-Fi 保护访问协议。WPA 作为过渡标准引入 TKIP 与 Michael MIC；WPA2（IEEE 802.11i）全面采用高强度的 AES-CCMP 加密算法与四次握手动态密钥派生机制，是目前最广泛部署的无线安全标准。"],
            ["5）EAP", "可扩展认证协议（Extensible Authentication Protocol），是一种支持多种认证机制（如 EAP-TLS、PEAP、EAP-TTLS）的认证框架，在企业级 802.1X 无线网络中用于 STA 与 RADIUS 服务器之间的安全认证。"],
            ["6）SSID / ESSID", "服务集标识符（Service Set Identifier），用于区分不同无线网络的可读名称（如本实验的 YNU-161-OpenWiFi）；ESSID 指由多个 AP 组成同一扩展服务集时共享的统一无线网络名称，支持无缝漫游。"],
            ["7）BSSID", "基本服务集标识符（Basic Service Set Identifier），在基础结构模式中即无线 AP 射频接口的 48 位 MAC 地址（本实验为 02:00:00:00:00:00），用于在数据链路层唯一标识某一台具体 AP。"],
        ],
        [3.4, 12.8],
    )

    add_h2(doc, "3. 无线明文用户名与密码捕获的关键步骤")
    add_body(doc, "步骤一：部署开放式无线 AP 与目标 HTTP 服务。在 SEED 虚拟机中利用 mac80211_hwsim 创建虚拟无线环境，配置 hostapd 启动无加密热点 YNU-161-OpenWiFi（192.168.161.1/24），并在 192.168.161.1:8080 启动本地模拟登录服务。", indent=False)
    add_body(doc, "步骤二：开启无线空口监听抓包。激活虚拟监控接口 hwsim0，运行 sudo tcpdump -i hwsim0 -U -w - > /tmp/exp2_http_sniff.pcap，开始实时记录经过无线信道的所有 802.11 帧。", indent=False)
    add_body(doc, "步骤三：模拟用户无线接入与明文登录。在隔离命名空间 sta1 中通过 wpa_supplicant 连接 YNU-161-OpenWiFi 并配置 IP 192.168.161.10/24，随后模拟客户端向 http://192.168.161.1:8080/login 发送包含用户名与口令参数的 HTTP POST 登录请求。", indent=False)
    add_body(doc, "步骤四：初步校验捕获文件。停止抓包后将文件保存至 ~/161/wireless/exp2/exp2_http_sniff.pcap，使用 tshark 过滤 http.request.method == POST，可见第 21 号帧完整记录了客户端 192.168.161.10（MAC: 02:00:00:00:01:00）发往 AP 192.168.161.1（MAC: 02:00:00:00:00:00）的 /login 请求，如图 2-1 所示。", indent=False)
    add_figure(doc, "exp2/01-attack-env-capture.png", "图 2-1  开放式无线网络抓包文件验证与 tshark 筛选 HTTP POST 登录帧截图")

    add_h2(doc, "4. 将 .pcap 导入 Wireshark 进行协议解析与关键字段标记")
    add_body(
        doc,
        "将捕获的 exp2_http_sniff.pcap 导入 Wireshark，在显示过滤栏输入 http.request.method == \"POST\" 精确定位第 21 号数据包（如图 2-2 所示）。逐层展开协议树可以清晰看到无线链路至应用层的完整封装与明文泄露特征："
    )
    add_body(doc, "• Radiotap Header & 802.11 radio information：记录捕获时的无线物理层元数据（频率 2437 MHz、信道 6、数据速率等）；", indent=False)
    add_body(doc, "• IEEE 802.11 Data：源地址 STA=02:00:00:00:01:00，目的地址/BSSID=02:00:00:00:00:00，标志位 Protected=0，表明链路层未加密；", indent=False)
    add_body(doc, "• Internet Protocol Version 4 & TCP：源 IP 192.168.161.10、目的 IP 192.168.161.1、目的端口 8080；", indent=False)
    add_body(doc, "• Hypertext Transfer Protocol & HTML Form URL Encoded：POST /login HTTP/1.1 请求体未作任何加密保护，表单字段（用户名与测试口令）在 Wireshark 解析面板与十六进制数据窗格中直接以明文呈现。", indent=False)
    add_figure(doc, "exp2/02-wireshark-http-creds.png", "图 2-2  Wireshark 解析开放式 Wi-Fi 捕获的明文 HTTP POST 登录报文截图")

    add_h2(doc, "5. Sniffer / Wireshark 工具的工作原理")
    add_body(
        doc,
        "Sniffer/Wireshark 的工作流程可分为“底层捕获—过滤缓冲—协议解码”三个阶段：（1）网卡配置：在有线网中将网卡设为混杂模式（Promiscuous Mode），在无线网中则需将无线网卡切换至监听模式（Monitor Mode），使网卡绕过硬件 MAC 地址过滤，接收所在信道上的全部 802.11 帧（含 Radiotap 头部）；（2）嗅探条件：监听节点需位于目标无线信号的物理覆盖半径内、锁定与目标 AP 一致的频段与信道，且具备管理员/抓包权限（CAP_NET_RAW）；（3）基本功能：借助底层 libpcap/Npcap 捕获驱动与 BPF（伯克利包过滤器）高效截取报文并保存为 .pcap/.pcapng 格式，再利用内置数百种协议解析器（Dissector）对各层协议头与载荷进行逐层拆解、会话流重组（Follow TCP/HTTP Stream）与统计分析。"
    )

    add_h1(doc, "三、思考题")

    add_h2(doc, "1. 结合 WPA/WPA2 实现简述认证与加密手段，并归纳提高 Wi-Fi 认证安全的措施")
    add_body(
        doc,
        "在 WPA/WPA2 体系中，认证分为两种典型模式：（1）个人模式（WPA/WPA2-PSK）：所有终端共享同一预共享密钥（Pre-Shared Key），通过 PBKDF2-HMAC-SHA1 派生 PMK，并在接入时经由 EAPOL 四次握手双向验证双方确实持有相同密钥；（2）企业模式（WPA/WPA2-Enterprise）：基于 IEEE 802.1X 端口访问控制框架，由认证器（AP）将终端（STA）的 EAP 认证消息中继至后端 RADIUS 认证服务器，支持 EAP-TLS（双向数字证书）、PEAP 等高安全认证方式。在加密方面，WPA 采用临时密钥完整性协议（TKIP）配合 RC4 与 Michael MIC，而 WPA2 采用基于 AES 分组密码的 CCMP（计数器模式密码块链消息认证码协议），同时提供高强度机密性与完整性保护。"
    )
    add_body(
        doc,
        "提高 Wi-Fi 认证安全的两项核心措施：（1）升级至 WPA3-SAE（Simultaneous Authentication of Equals）并强制启用管理帧保护（PMF, IEEE 802.11w），利用 Dragonfly 零知识口令认证抵御离线字典分析与解除认证伪造攻击；（2）在企业或校园网中部署 802.1X/EAP-TLS 双向证书认证替代静态共享口令，实现“一人一证”与单用户会话密钥隔离。"
    )

    add_h2(doc, "2. 在有线网络与无线网络中使用 Sniffer/Wireshark 的区别")
    add_table(
        doc,
        ["对比维度", "有线网络环境", "无线网络环境"],
        [
            ["传输介质与监听范围", "现代交换式以太网存在端口隔离，通常只能看到本机流量，需借助端口镜像（SPAN）或网络分路器", "无线电波在共享空口广播，处于信号覆盖范围内的监听节点无需物理接入即可被动截获同信道全部帧"],
            ["网卡工作模式", "混杂模式（Promiscuous Mode）", "监听模式（Monitor Mode），需额外指定或跳频扫描目标信道"],
            ["捕获帧格式与元数据", "标准 IEEE 802.3 以太网帧，不含物理层射频信息", "IEEE 802.11 管理帧/控制帧/数据帧，且附带 Radiotap 头（RSSI、信道、速率等）"],
            ["链路层加密影响", "局域网二层通常不加密（除 MACsec 外），可直接解析上层报文", "若启用 WPA2/WPA3 加密，空口数据帧密文不可直接读取，需合法密钥与握手帧或仅能分析未加密管理帧"],
        ],
        [3.2, 6.5, 6.5],
    )

    add_h2(doc, "3. 其他无线设备接入路由器后，捕获的数据报文提供了哪些路由器信息？")
    add_body(
        doc,
        "当其他无线终端扫描并接入该无线路由器时，捕获到的管理帧（Beacon、Probe Response、Association Response）及基础控制/网络帧（ARP、DHCP）会暴露以下关于路由器的关键信息：（1）无线标识：网络名称 SSID 与路由器无线接口 MAC 地址（BSSID），通过 MAC 前 3 字节 OUI 可进一步推断路由器硬件厂商；（2）射频参数：工作频段、当前信道（如 Ch.6 / 2437 MHz）、信道带宽、支持传输速率与 Beacon 发送周期；（3）安全能力：RSN/WPA 信息元素中宣告的认证方式（Open/PSK/SAE/802.1X）、加密套件（TKIP/CCMP/GCMP）及是否启用 PMF；（4）三层网络配置：路由器网关 IP 地址（如 192.168.161.1）、子网掩码、DHCP 地址池范围与 DNS 服务器地址等。"
    )

    add_h2(doc, "4. 针对本次实验模拟的明文嗅探给出防御方法")
    add_body(doc, "1）启用强链路层无线加密：彻底杜绝开放式无加密 Wi-Fi，至少配置 WPA2-Personal（AES-CCMP）并优先升级至 WPA3-SAE，使每个终端与 AP 之间建立独立的动态会话密钥（PTK），确保空口数据包无法被旁路嗅探直接还原；", indent=False)
    add_body(doc, "2）全站强制使用端到端应用层加密（HTTPS/TLS 1.3）：即使在不可信的公共 Wi-Fi 环境下，登录认证与敏感业务必须通过 HTTPS 传输并开启 HSTS，防止表单凭据以明文出现在网络报文中；", indent=False)
    add_body(doc, "3）公共无线环境下叠加 VPN 加密隧道：远程访问或接入公共热点时使用 IPSec/WireGuard/OpenVPN 加密隧道，对全部 IP 流量实施二次封装保护，阻断中间人与空口嗅探风险。", indent=False)

    out_path = os.path.join(OUT_DIR, "实验2_无线攻击与协议安全分析_20241120161_廖川缘.docx")
    doc.save(out_path)
    print("Saved:", out_path)


def build_exp3():
    doc = create_base_doc("实验3  无线工具的使用")

    add_h1(doc, "一、实验目的")
    add_body(doc, "1. 在无线网络通信报文嗅探的基础上，深入理解入侵检测系统（IDS）的工作模式与部署方式；", indent=False)
    add_body(doc, "2. 结合实验要求（“除 AirSnort 外可以选择其他合适的 IDS 进行实践”），在 SEED 虚拟机无线 AP 接口上开展 Snort 入侵检测系统实践，掌握自定义规则编写与实时告警验证；", indent=False)
    add_body(doc, "3. 掌握 IDS 的两个核心构成部分——检测/推理引擎与特征规则库，并理解字典生成模式与高强度口令设计原则。", indent=False)

    add_h1(doc, "二、实验内容")

    add_h2(doc, "1. AirSnort 的实现原理及与 Snort 的对比分析")
    add_body(
        doc,
        "AirSnort 是一款早期针对 IEEE 802.11 WEP 协议的无线安全分析工具。其实现原理是：将无线网卡置于监听模式（Monitor Mode），被动收集目标无线网络中大量加密传输的 802.11 数据帧，从中筛选并统计存在密码学偏差的 RC4 弱初始化向量（Weak IV，基于 Fluhrer-Mantin-Shamir 即 FMS 算法）。当收集到足够数量的弱 IV 样本包后，通过统计分析即可逐步推导出 WEP 共享密钥。由于 WEP 协议早已被淘汰，现代无线与网络入侵检测实践中通常采用功能完备的开源 IDS（如 Snort、Suricata 或 Kismet WIDS）。"
    )
    add_table(
        doc,
        ["对比维度", "AirSnort", "Snort（本实验实践 IDS）"],
        [
            ["核心定位", "早期无线 WEP 密钥恢复与弱点评估工具", "经典开源网络入侵检测与防御系统（NIDS/NIPS）"],
            ["工作原理", "被动监听无线信道，基于 FMS 统计分析破解 WEP 弱 IV", "结合 libpcap 抓包、协议预处理器与特征匹配/推理引擎，按规则实时检测异常流量并告警"],
            ["适用范围", "仅适用于已淘汰的 802.11 WEP 无线网络", "适用于有线以太网及无线 AP 汇聚侧（如本实验 wlan0 接口），可检测扫描、DoS、注入、木马等多类攻击"],
            ["核心构成", "无线监听采集模块 + WEP 弱 IV 统计分析模块", "数据包嗅探器 + 预处理器 + 检测推理引擎 + 可扩展规则库（/etc/snort/rules/）+ 告警输出模块"],
        ],
        [2.8, 6.2, 7.2],
    )
    add_body(
        doc,
        "本实验在 SEED Ubuntu 20.04 虚拟机中验证了已部署的 Snort 2.9.7.0 GRE 环境及其位于 /etc/snort/rules/ 下的内置社区规则集（包含 attack-responses.rules、backdoor.rules、community-dos.rules、community-exploit.rules 等），如图 3-1 所示。"
    )
    add_figure(doc, "exp3/02-snort-env-rules.png", "图 3-1  SEED 虚拟机中 Snort IDS 版本信息及内置规则集目录截图")

    add_h2(doc, "2. 网卡的工作模式分析及 AirSnort 所需模式")
    add_table(
        doc,
        ["网卡工作模式", "工作原理与典型用途"],
        [
            ["Managed（管理/客户端模式）", "普通无线终端（STA）的默认模式，仅与指定 AP 关联并只接收发往本机 MAC 或广播/组播的数据帧。"],
            ["Master（主控/AP 模式）", "使无线网卡充当无线接入点（如本实验中的 wlan0 + hostapd），负责广播 Beacon 帧并管理多个 STA 接入。"],
            ["Ad-Hoc / IBSS（对等模式）", "终端之间不经过 AP 直接点对点互联，适用于临时无基础设施自组网。"],
            ["Promiscuous（混杂模式）", "主要用于有线网卡或已关联的无线网卡，关闭 MAC 地址过滤以接收同一局域网/BSS 内的所有数据帧，但无法捕获未关联网络及 802.11 物理/管理帧。"],
            ["Monitor（监听模式）", "无线网卡专用模式，无需关联任何 AP 即可被动捕获当前射频信道上所有原始 IEEE 802.11 管理帧、控制帧与数据帧（含 Radiotap 头部与 IV 字段）。"],
        ],
        [4.2, 12.0],
    )
    add_body(
        doc,
        "结论：为了保证 AirSnort（以及无线协议分析器 Wireshark/Kismet）能够正常工作，必须保证无线网卡工作在 Monitor（监听）模式之下，因为只有监听模式才能在不加入目标 BSS 的前提下，完整获取空口原始 802.11 数据帧头及包含初始化向量（IV）在内的全部链路层字段。"
    )

    add_h2(doc, "3. AirSnort 恢复早期 WEP 密钥的基本方法与过程（原理简述）")
    add_body(
        doc,
        "从协议安全理论角度，AirSnort 针对早期 WEP 无线局域网密钥恢复的基本过程包含四个阶段：（1）开启监听：将支持监听模式的无线网卡锁定至目标 AP 所在信道；（2）被动采集：持续嗅探目标 BSSID 的加密数据帧，提取每个数据帧头部的 24 位明文 IV 以及首个密文字节（因 IEEE 802.2 LLC SNAP 头部首字节恒为 0xAA，异或即可直接得到密钥流首字节）；（3）筛选弱 IV：识别形如 (B+3, 255, X) 的 FMS 弱初始化向量（每类弱 IV 对密钥字节 B 存在显著统计偏差）；（4）统计还原：当采集到数百万个加密包（含数千个有效弱 IV）后，对各字节候选值进行投票计数，逐字节恢复完整的 40 位或 104 位 WEP 密钥。现代无线网络已采用 WPA2-AES/WPA3-SAE，彻底消除了该弱点。"
    )

    add_h2(doc, "4. 字典生成规则（模式）、高强度密码特征及 Snort IDS 实践验证")
    add_body(
        doc,
        "在口令安全审计与强度评估中，常见字典生成工具（如 Crunch、CUPP、Hashcat 规则引擎等）的生成模式可归纳为四类：（1）字符集穷举与掩码模式（如指定长度范围与字符集模板，例如 8 位纯数字或 4 字母+4 数字）；（2）社会工程学组合模式（围绕姓名拼音、生日、学号、手机号、组织简称进行排列拼接）；（3）基于基础词库的变异规则模式（大小写翻转、前后缀追加常见年份/符号、Leet 字符替换如 a->@、o->0）；（4）基于真实泄露口令语料的马尔可夫链/概率排序模式。"
    )
    add_body(
        doc,
        "对应地，“高强度”密码应具备以下主要特征：（1）足够长度（建议 ≥12～16 个字符，大幅提升暴力搜索指数空间）；（2）高字符集复杂度（同时混合大写字母、小写字母、数字和特殊符号）；（3）高随机性与不可预测性（不包含姓名、生日、学号、键盘连续序列或常见英语词典单词）；（4）唯一性与周期轮换（不同系统与无线网络不复用同一口令）。"
    )
    add_body(
        doc,
        "为实践无线网络入侵检测系统，本实验在无线 AP 所在主机上编写了自定义 Snort 本地检测规则文件 ~/161/wireless/exp3/local_161.rules，对流经无线接口 wlan0 的 ICMP 探测与 HTTP 访问行为实施实时监测；随后启动 Snort（snort -A console -q -c local_161.rules -i wlan0），并从无线客户端 sta1（192.168.161.10）向无线 AP（192.168.161.1）发起 ICMP Ping 探测。如图 3-2 所示，Snort 推理引擎成功匹配规则 sid:1000161，在控制台实时输出了 4 条精准告警日志。"
    )
    add_figure(doc, "exp3/01-snort-ids-rules.png", "图 3-2  自定义 Snort IDS 规则文件与无线 AP 接口实时告警验证截图")

    add_h1(doc, "三、思考题")

    add_h2(doc, "1. AirSnort 作为无线监测/分析工具的主要优点")
    add_body(
        doc,
        "AirSnort 的主要优点体现在：（1）完全被动监听，隐蔽性强：工作时不向无线网络主动注入任何伪造数据包，不会干扰正常业务通信，也不易被主动防御机制察觉；（2）开源免费且轻量易用：提供简洁图形界面，能够自动扫描周边 AP、分类统计普通帧与弱 IV 帧数量；（3）教学与安全评估价值突出：直观揭示了 WEP 协议 RC4 弱 IV 的密码学漏洞，推动了行业向 WPA2/WPA3 迁移。"
    )

    add_h2(doc, "2. 漏报率（FNR）与误报率（FPR）的具体含义及计算方法")
    add_body(
        doc,
        "在评估 Snort、AirSnort 等入侵检测系统性能时，基于检测结果的混淆矩阵（TP：真正例/成功检出的真实攻击；FN：假负例/漏检的真实攻击；FP：假正例/将正常流量误判为攻击；TN：真负例/正确放行的正常流量），两个核心指标定义如下："
    )
    add_body(doc, "• 漏报率（False Negative Rate, FNR）：指实际发生的攻击事件中，未被 IDS 检测到而漏放的比例。漏报会导致真实入侵逃逸，安全危害最大。计算公式：FNR = FN / (TP + FN) × 100%。", indent=False)
    add_body(doc, "• 误报率（False Positive Rate, FPR）：指实际正常的网络流量中，被 IDS 错误标记为攻击告警的比例。误报过高会引发“告警疲劳”，消耗运维精力。计算公式：FPR = FP / (FP + TN) × 100%。", indent=False)
    add_body(
        doc,
        "在实际部署中，漏报率与误报率往往存在此消彼长的权衡关系，需要通过精细化编写特征规则、结合协议状态上下文与基线阈值调优，在严控漏报率的前提下尽量降低误报率。"
    )

    add_h2(doc, "3. 结合 Snort 规则文件实例分析规则的构成部分")
    add_body(doc, "选取本实验 ~/161/wireless/exp3/local_161.rules 中的两条自定义规则为例：", indent=False)
    add_code_block(
        doc,
        'alert icmp any any -> 192.168.161.1 any (msg:"YNU-161 IDS Alert: ICMP Ping to Wireless AP"; sid:1000161; rev:1;)\n'
        'alert tcp  any any -> 192.168.161.1 80  (msg:"YNU-161 IDS Alert: HTTP Request to AP"; sid:1000162; rev:1;)'
    )
    add_body(doc, "每条 Snort 规则均由“规则头（Rule Header）”和括号内的“规则选项（Rule Options）”两部分组成：", indent=False)
    add_table(
        doc,
        ["组成部分", "示例字段", "含义与作用"],
        [
            ["规则动作 (Action)", "alert", "匹配成功后的处置方式，包括 alert（告警并记录）、log（记录）、pass（忽略）、drop（IPS 模式下丢弃）"],
            ["协议类型 (Protocol)", "icmp / tcp", "指定匹配的网络/传输层协议（支持 tcp、udp、icmp、ip）"],
            ["源地址与源端口", "any  any", "指定数据包来源 IP 网段与端口范围，any 表示任意地址或任意端口"],
            ["方向操作符", "->", "表示单向流量匹配（从源到目的）；若为 <> 则表示双向匹配"],
            ["目的地址与目的端口", "192.168.161.1  any / 80", "指定受保护目标（本实验无线 AP 网关 192.168.161.1 及 80 端口）"],
            ["规则选项 (Options)", "msg / sid / rev", "msg 定义告警提示文本；sid 为规则唯一编号（本地自定义规则通常 ≥1000000）；rev 为规则修订版本号；此外还可扩展 content、pcre、threshold 等深度特征匹配选项。"],
        ],
        [3.4, 4.4, 8.4],
    )

    out_path = os.path.join(OUT_DIR, "实验3_无线安全工具与IDS防御实践_20241120161_廖川缘.docx")
    doc.save(out_path)
    print("Saved:", out_path)


def build_exp4():
    doc = create_base_doc("实验4  WPA/WPA2协议分析")

    add_h1(doc, "一、实验目的")
    add_body(doc, "1. 深入掌握 WPA/WPA2 无线安全协议的体系结构、密钥层次与 EAPOL 四次握手认证原理；", indent=False)
    add_body(doc, "2. 理解 WPA/WPA2 协议安全评估所需的关键握手报文条件，掌握利用 Wireshark/tshark 捕获并分析认证协议帧的方法；", indent=False)
    add_body(doc, "3. 理解字典与口令强度对 WPA2-PSK 安全性的影响，并通过对比实验掌握 WPA3-SAE 协议抵御离线字典分析的核心机制。", indent=False)

    add_h1(doc, "二、实验内容")

    add_h2(doc, "1. WPA/WPA2 协议的具体内容及认证工作过程")
    add_body(
        doc,
        "WPA（Wi-Fi Protected Access）与 WPA2（IEEE 802.11i 标准）是为彻底取代存在严重缺陷的 WEP 而设计的无线安全协议体系。WPA2 分为个人版（WPA2-Personal/PSK）和企业版（WPA2-Enterprise/802.1X+EAP），其核心安全机制包括：采用基于 AES 的 CCMP 加密协议提供高强度机密性与完整性保护，使用 48 位分组号（PN）防范重放攻击，并通过动态密钥派生确保每次会话使用唯一密钥。"
    )
    add_body(
        doc,
        "WPA2-PSK 认证与密钥协商过程分为两步：（1）主密钥派生：AP 与 STA 双方各自以预共享口令（Passphrase）和网络名称（SSID）为输入，经 PBKDF2-HMAC-SHA1 算法执行 4096 次迭代计算生成 256 位成对主密钥 PMK；（2）EAPOL 四次握手（4-Way Handshake）："
    )
    add_body(doc, "• Message 1 of 4（AP -> STA）：AP 生成随机数 ANonce 并发送给 STA；STA 收到后结合自身生成的 SNonce、双方 MAC 地址及 PMK 计算出成对临时密钥 PTK（含 KCK、KEK、TK）；", indent=False)
    add_body(doc, "• Message 2 of 4（STA -> AP）：STA 将 SNonce 以及使用 KCK 计算的消息完整性校验码（MIC）发送给 AP；AP 据此派生相同 PTK 并验证 MIC，确认 STA 持有合法 PMK；", indent=False)
    add_body(doc, "• Message 3 of 4（AP -> STA）：AP 验证通过后，构造组临时密钥 GTK 并携带 MIC 发送给 STA，通知安装 PTK/GTK；", indent=False)
    add_body(doc, "• Message 4 of 4（STA -> AP）：STA 返回确认帧并完成密钥安装，此后无线数据帧全部采用 AES-CCMP 加密传输。", indent=False)
    add_body(
        doc,
        "本实验在 SEED 虚拟机中利用 hostapd 搭建 WPA2-PSK（CCMP）无线热点 YNU-161-WPA2，并让命名空间 sta1 中的 wpa_supplicant 关联认证，同时通过 hwsim0 捕获完整无线交互保存为 exp4_wpa2.pcap。在 Wireshark 中过滤 eapol 后，清晰观察到完整的四次握手帧（第 70、72、74、76 号帧，对应 Message 1～4 of 4），如图 4-1 所示。"
    )
    add_figure(doc, "exp4/01-wpa2-handshake-wireshark.png", "图 4-1  Wireshark 捕获 WPA2-PSK 完整四次握手（EAPOL Message 1～4 of 4）截图")

    add_h2(doc, "2. 核心网络与密码学名词含义")
    add_table(
        doc,
        ["名词", "含义说明"],
        [
            ["1）IV（初始向量）", "Initialization Vector，是在流密码或分组密码工作模式中引入的随机或递增初始值，目的是确保相同明文与相同密钥加密后产生不同的密文（WEP 中 24-bit IV 过短导致复用漏洞，WPA2 改用 48-bit PN）。"],
            ["2）CRC（循环冗余校验）", "Cyclic Redundancy Check，一种基于多项式除法的线性检错编码，用于检测数据链路层传输中的随机比特错误；因其具备线性特性，不能替代密码学消息认证码（MIC/HMAC）防篡改。"],
            ["3）DHCP", "动态主机配置协议（Dynamic Host Configuration Protocol），工作在应用层（UDP 67/68 端口），负责在终端接入无线网络后自动分配 IP 地址、子网掩码、默认网关与 DNS 服务器参数。"],
            ["4）ARP", "地址解析协议（Address Resolution Protocol），用于在局域网内通过广播请求将已知的 IPv4 逻辑地址解析为对应的 48 位数据链路层 MAC 物理地址。"],
        ],
        [3.4, 12.8],
    )

    add_h2(doc, "3. 字典在 WPA/WPA2 口令安全性分析中的作用与效果分析")
    add_body(
        doc,
        "与 WEP 不同，WPA2-PSK 的 AES-CCMP 算法本身不存在可直接反推密钥的统计弱点，但 EAPOL 四次握手中的关键参数（SSID、AP MAC、STA MAC、ANonce、SNonce 以及 Message 2 中的 MIC）均以明文形式在空口交互。因此，若用户设置了低熵弱口令，攻击者在截获四次握手帧后便可在离线环境中通过遍历字典候选口令、逐一执行 PBKDF2 与 PTK/MIC 计算并与抓包 MIC 比对来验证口令正确性。"
    )
    add_body(
        doc,
        "由此可见，离线字典分析能否命中完全取决于两点：（1）目标口令是否落在字典覆盖集合内（字典大小、社工针对性与变异规则）；（2）口令自身的熵值与长度。从计算复杂度验证：对于 8 位纯数字口令，空间仅 10^8 级，在离线字典评估中极易暴露；而当采用 16 位混合大小写字母、数字与符号的随机强口令（字符集 94，空间约 94^16 ≈ 3.7×10^31）时，结合 PBKDF2 的 4096 次 SHA-1 迭代开销，即使动用海量算力也无法在现实时间内穷举，字典命中概率趋近于零。"
    )

    add_h2(doc, "4. WPA/WPA2 加密信号安全审计的标准工作流程（协议分析）")
    add_body(
        doc,
        "需要说明的是，AirSnort 仅支持早期 WEP 协议的弱 IV 统计恢复，无法用于 WPA/WPA2。针对 WPA/WPA2 协议的标准安全审计与分析流程包括四个步骤：（1）信道监听：将无线网卡切换至 Monitor 模式并锁定目标 AP 工作信道；（2）握手捕获：被动等待无线客户端重新连接，捕获包含目标 SSID、BSSID 及完整 EAPOL Message 1～4（至少 M1+M2 或 M2+M3）的 .pcap 握手文件（如本实验的 exp4_wpa2.pcap）；（3）协议校验：利用 Wireshark/tshark 校验握手帧的 Key Replay Counter、ANonce/SNonce 与 Key MIC 字段完整性；（4）合规口令强度审计：在获得授权的测试环境中，依据已知参数验证是否存在弱口令风险，从而指导管理员及时更换强密钥或升级协议。"
    )

    add_h2(doc, "5. WPA3-SAE 协议对比实验与安全性验证")
    add_body(
        doc,
        "为对比 WPA3 与 WPA2 的协议差异，本实验在 SEED 虚拟机中将 hostapd 与 wpa_supplicant 重新配置为纯 WPA3-Personal 模式（wpa_key_mgmt=SAE、ieee80211w=2 强制启用 PMF 管理帧保护、SSID=YNU-161-WPA3），通过 hwsim0 捕获完整认证与关联过程保存为 exp4_wpa3.pcap，并使用 tshark 将 WPA2 与 WPA3 关键帧输出对比（如图 4-2 所示）。"
    )
    add_figure(doc, "exp4/02-wpa2-vs-wpa3-protocol.png", "图 4-2  WPA2-PSK 四次握手与 WPA3-SAE Dragonfly 认证帧 tshark 对比截图")
    add_body(
        doc,
        "从图 4-2 可见，WPA3 在进入 EAPOL 四次握手前，新增了 4 个基于椭圆曲线密码学的 802.11 Authentication（SAE Commit 双向交换与 SAE Confirm 双向确认，第 64、66、68、70 号帧）交互过程，即 Dragonfly 零知识对等认证握手。针对题目思考：“使用相同的工具和字典对 WPA3 进行离线破解能否成功？在字典中添加密码的部分片段是否能成功？”结论均是否定的，原因如下："
    )
    add_body(doc, "1）无法进行离线字典破解：WPA3-SAE 不再直接以静态 PMK 作为密钥派生起点，而是通过每次连接临时生成的随机数与椭圆曲线点乘实时协商高熵会话 PMK，被动抓包者无法在离线状态下验证任意候选口令是否匹配，每次猜测都必须在线与 AP 实时交互并受限速/锁定策略约束；", indent=False)
    add_body(doc, "2）具备前向安全性（Forward Secrecy）：即使口令在未来发生泄露，此前已捕获的历史加密无线流量也无法被解密；", indent=False)
    add_body(doc, "3）添加密码部分片段同样无法成功：SAE 的密码元素（PWE）构造及哈希/群运算具有雪崩效应，哪怕仅差一个字符，生成的椭圆曲线点与 Confirm 校验值也会完全不同，且协议不泄露任何关于口令部分匹配的侧信道反馈。", indent=False)

    add_h1(doc, "三、思考题")

    add_h2(doc, "1. WEP 协议中 RC4 算法的安全隐患及解决方法")
    add_body(
        doc,
        "安全隐患：（1）24 位 IV 空间过小（仅 2^24 ≈ 1677 万种），繁忙网络中数小时即发生 IV 碰撞，导致相同密钥流复用，攻击者将两段密文异或即可消去密钥流还原明文；（2）RC4 密钥调度算法（KSA）存在 FMS 弱 IV 偏差，结合固定的静态 WEP 根密钥，被动收集弱 IV 即可逐字节泄露密钥；（3）使用线性 CRC-32 作为完整性校验（ICV），攻击者可在不知密钥情况下按位翻转密文并同步修正 CRC，实施报文篡改与重放。"
    )
    add_body(
        doc,
        "解决方法与途径：（1）短期兼容过渡途径（WPA/TKIP）：将 IV 扩展为 48 位序列号防重放、引入逐包密钥混合函数阻断弱 IV、用非线性 Michael MIC 取代 CRC-32；（2）根本彻底解决途径（WPA2/WPA3）：全面淘汰 RC4 流密码，改用经过严格密码学验证的 AES-CCMP 或 AES-GCMP 认证加密算法，并结合动态四次握手与 SAE 认证机制。"
    )

    add_h2(doc, "2. 结合实验说明影响 WPA/WPA2 协议安全性的关键因素")
    add_body(
        doc,
        "结合本实验抓包与协议分析，决定 WPA2-PSK 能否抵御离线字典分析的关键因素主要有四点：（1）预共享口令的复杂度与熵值（最核心因素，弱口令或常见词典口令存在极高风险）；（2）是否能够捕获到完整的 EAPOL 四次握手帧（或 PMKID 扩展字段）；（3）PBKDF2-HMAC-SHA1 的 4096 次迭代计算开销与评估方的离线计算能力；（4）SSID 名称的唯一性（通用默认 SSID 如 TP-LINK 等可能命中预计算的彩虹表，自定义唯一 SSID 如 YNU-161-WPA2 可有效抵御预计算表攻击）。"
    )

    add_h2(doc, "3. 针对 WPA/WPA2 安全风险的有效防御方式及实验验证")
    add_body(doc, "1）升级至 WPA3-SAE 并强制开启 PMF（IEEE 802.11w）：如本实验图 4-2 所示，在 hostapd 中配置 wpa_key_mgmt=SAE 与 ieee80211w=2 后，终端认证切换为 Dragonfly SAE Commit/Confirm 握手且管理帧受到完整性保护，从协议层彻底阻断离线字典分析与伪造 Deauth 断网攻击；", indent=False)
    add_body(doc, "2）部署 WPA2/WPA3-Enterprise（802.1X + EAP-TLS）：在校园和企业网络中摒弃共享 PSK，为每位用户颁发独立数字证书并由 RADIUS 服务器认证，每个终端拥有独立动态 PMK，消除单点口令泄露风险；", indent=False)
    add_body(doc, "3）关闭 WPS（Wi-Fi Protected Setup）并设置高熵随机长密钥：彻底消除 WPS PIN 码分段暴力枚举漏洞，并配合定期轮换密钥与关闭非必要广播暴露面。", indent=False)

    add_h2(doc, "4. 结合密钥安全分析归纳“强密钥”应满足的条件")
    add_body(doc, "1）长度充足：对于 WPA2/WPA3 预共享密钥，建议长度不少于 16 个字符（最高支持 63 字符），使暴力枚举在计算上不可行；", indent=False)
    add_body(doc, "2）字符集多样性与高信息熵：均匀混合大小写字母、数字与特殊符号，由密码学安全伪随机数生成器（CSPRNG）生成，确保信息熵达到 80 bit 以上；", indent=False)
    add_body(doc, "3）抗社会工程学与字典攻击：绝不包含个人姓名、生日、学号、电话、机构名称、常见英语/拼音词汇或简单键盘规律；", indent=False)
    add_body(doc, "4）唯一性与生命周期管理：不同无线网络与服务独立设密、绝不复用，在人员变动或怀疑泄露时及时轮换，并与自定义非默认 SSID 协同使用。", indent=False)

    out_path = os.path.join(OUT_DIR, "实验4_WPA_WPA2与WPA3协议分析_20241120161_廖川缘.docx")
    doc.save(out_path)
    print("Saved:", out_path)


if __name__ == "__main__":
    build_exp1()
    build_exp2()
    build_exp3()
    build_exp4()
    print("ALL 4 WIRELESS REPORTS GENERATED!")
