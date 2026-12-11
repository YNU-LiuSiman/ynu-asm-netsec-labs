# -*- coding: utf-8 -*-
"""
基于老师下发的 4 份原始 .doc（已通过 WPS 无损另存为 tmp/wireless_tpl/exp1..4.docx）
严格保留原始排版、抬头、字体、下划线、编号结构，绝不新增多余表格，仅在原位填充作答内容与实测截图。
"""
import os
import docx
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
TPL_DIR = os.path.join(ROOT, "tmp", "wireless_tpl")
OUT_DIR = os.path.join(ROOT, "task", "顺便完成无线网络空间安全的作业")
SHOT_DIR = os.path.join(ROOT, "screenshots", "wireless")


def style_run(run, font_zh="宋体", font_en="Times New Roman", size_pt=10.5, bold=False, color=None, underline=False):
    run.font.name = font_en
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = docx.oxml.OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), font_zh)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.underline = underline
    if color:
        run.font.color.rgb = RGBColor(*color)


def fill_student_info(doc):
    """在原模板第 3 段（index 2）的下划线空格处填入 学号 与 姓名，保持原格式与下划线长度一致。"""
    p = doc.paragraphs[2]
    runs = p.runs
    for i, r in enumerate(runs):
        if "学号" in r.text:
            for j in range(i + 1, len(runs)):
                if "姓名" in runs[j].text:
                    break
                if runs[j].underline and runs[j].text.strip() == "":
                    runs[j].text = " 20241120161  "
                    for k in range(j + 1, len(runs)):
                        if "姓名" in runs[k].text:
                            break
                        if runs[k].underline:
                            runs[k].text = ""
                    break
        if "姓名" in r.text:
            for j in range(i + 1, len(runs)):
                if "成绩" in runs[j].text:
                    break
                if runs[j].underline and runs[j].text.strip() == "":
                    runs[j].text = "   廖川缘    "
                    for k in range(j + 1, len(runs)):
                        if "成绩" in runs[k].text:
                            break
                        if runs[k].underline:
                            runs[k].text = ""
                    break


def apply_question_spacing(orig_paras):
    """拉开题目与题目、小节与小节之间的间距，避免全文挤在一起。"""
    for idx, p in enumerate(orig_paras):
        txt = p.text.strip()
        is_num = p._p.pPr is not None and p._p.pPr.numPr is not None
        if txt.startswith("二、实验内容"):
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
        elif txt.startswith("三.") or txt.startswith("三、"):
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
        elif is_num:
            # 第一道题距“二、实验内容”或“三. 思考题”近一些，其余每道题与上一题答案明显隔开
            prev_txt = orig_paras[idx - 1].text.strip() if idx > 0 else ""
            if prev_txt.startswith("二、") or prev_txt.startswith("三"):
                p.paragraph_format.space_before = Pt(8)
            else:
                p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.keep_together = True


def fill_term_line(p, answer):
    """保留 '1）名词：' 前缀及原本的填空下划线样式，直接将解答填在横线上，并留出子题间距。"""
    colon_idx = None
    for i, r in enumerate(p.runs):
        if "：" in r.text or ":" in r.text:
            colon_idx = i
            pos = max(r.text.rfind("："), r.text.rfind(":"))
            r.text = r.text[: pos + 1]
            r.underline = False
            break
    if colon_idx is not None:
        for r in p.runs[colon_idx + 1 :]:
            r.text = ""
            r.underline = False
    else:
        for r in p.runs:
            r.text = ""
            r.underline = False
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    ans_run = p.add_run(" " + answer + " ")
    style_run(ans_run, size_pt=10.5, underline=True)


def clear_para(p):
    for r in p.runs:
        r.text = ""
        r.underline = False


def write_answer_blocks(doc, orig_paras, target_idx, blocks, insert_before_idx=None):
    """
    将 blocks（列表，每项为 ('text', str) / ('item', prefix, body) / ('code', str) / ('fig', rel_path, caption)）
    写入原文档的空白占位段落 orig_paras[target_idx]；多余块依次插在 orig_paras[insert_before_idx] 之前（或文档末尾）。
    若原占位段落带有下划线横线，则自动保留下划线格式。全程不使用任何表格。
    """
    anchor = orig_paras[insert_before_idx] if insert_before_idx is not None else None
    first_para = orig_paras[target_idx]
    preserve_ul = any(r.underline for r in first_para.runs)
    clear_para(first_para)

    def populate_para(p, item):
        kind = item[0]
        if kind == "text":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0.74)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.25
            r = p.add_run(item[1])
            style_run(r, size_pt=10.5, underline=preserve_ul)
        elif kind == "item":
            prefix, body = item[1], item[2]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0.74)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.25
            r0 = p.add_run(prefix)
            style_run(r0, size_pt=10.5, bold=True, underline=preserve_ul)
            r1 = p.add_run(body)
            style_run(r1, size_pt=10.5, underline=preserve_ul)
        elif kind == "code":
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(0.74)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(item[1])
            style_run(r, font_zh="宋体", font_en="Consolas", size_pt=9.0, color=(40, 48, 60))
        elif kind == "fig":
            rel_path, caption = item[1], item[2]
            full = os.path.join(SHOT_DIR, rel_path)
            assert os.path.exists(full), f"Missing screenshot: {full}"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(0)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(full, width=Inches(5.4))
            # 图题紧跟在后
            p_cap = anchor.insert_paragraph_before() if anchor is not None else doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.first_line_indent = Cm(0)
            p_cap.paragraph_format.space_before = Pt(0)
            p_cap.paragraph_format.space_after = Pt(5)
            rc = p_cap.add_run(caption)
            style_run(rc, size_pt=9.5, bold=True, color=(55, 65, 81))

    populate_para(first_para, blocks[0])
    for blk in blocks[1:]:
        new_p = anchor.insert_paragraph_before() if anchor is not None else doc.add_paragraph()
        populate_para(new_p, blk)


def build_exp1():
    doc = docx.Document(os.path.join(TPL_DIR, "exp1.docx"))
    fill_student_info(doc)
    orig_paras = list(doc.paragraphs)

    # [10]: 第1题 常见无线设备
    write_answer_blocks(
        doc,
        orig_paras,
        10,
        [
            ("text", "常见无线局域网（WLAN）基础设备主要包括无线路由器、无线接入点（AP）、无线网卡、无线网桥和无线控制器（AC）。针对无线网卡环节，本实验接入了一块实体外置 USB 3.0 双频无线网卡——联发科 MediaTek MT7612U（VID/PID：0e8d:7612，物理 MAC 地址 90:de:80:de:fd:89，802.11a/b/g/n/ac 双频，支持 2.4 GHz 与 5 GHz 频段）。在 Windows 宿主机下其识别为 WLAN 2（驱动 netr28ux.inf）；通过 VirtualBox USB 3.0（xHCI）透传进实验环境后，Linux 内核原生加载 mt76x2u 开源驱动并下发固件（0.0.00-b1），生成物理接口 wlan0，发射功率 19.00 dBm，如图 1-1 所示。"),
            ("fig", "exp1/00a-real-nic-driver.png", "图 1-1  实体外置无线网卡 MT7612U（0e8d:7612）USB 识别与 mt76x2u 驱动参数截图"),
            ("text", "使用 iw phy phy1 info 进一步核查该外置无线网卡的底层射频硬件能力，如图 1-2 所示：其支持 IBSS、managed、AP、AP/VLAN、monitor（监听）、mesh point 等全部 8 种接口模式，支持 WEP40/104、TKIP、CCMP-128/256、GCMP-128/256 与 CMAC（802.11w 管理帧保护）加密套件，并同时工作在 Band 1（2.4 GHz 1～13 信道）与 Band 2（5 GHz 36～165 信道），非常适合开展无线组网与协议捕获实验。"),
            ("fig", "exp1/00b-real-nic-capabilities.png", "图 1-2  实体外置无线网卡 MT7612U 支持模式、加密套件与双频信道能力截图"),
            ("item", "（1）无线路由器（Wireless Router）：", "集路由转发、NAT 地址转换、DHCP 服务、基础防火墙与无线 AP 功能于一体，通常配备 2.4 GHz / 5 GHz 全向天线，支持 Web 管理界面配置 SSID、信道、加密模式与访客网络，广泛用于家庭及小型办公场景。"),
            ("item", "（2）无线接入点（AP）：", "用于实现有线以太网与无线 802.11 信号之间的二层桥接，分胖 AP（独立配置管理）和瘦 AP（Fit AP，由 AC 集中下发配置），适用于校园、企业园区的大规模覆盖与漫游。"),
            ("item", "（3）无线网卡（Wireless NIC）：", "为终端主机提供无线信号收发能力，常见接口包括 PCIe、M.2 和 USB；支持 Managed（客户端）、Master（AP）、Monitor（监听）和 Ad-Hoc 等工作模式。在 Linux 环境下通过 nl80211/cfg80211 内核框架配置驱动参数，本次实验结合真实 MT7612U 外置网卡与内核 mac80211_hwsim 虚拟双卡环境协同完成验证。"),
            ("item", "（4）无线网桥与无线控制器（AC）：", "无线网桥常配合定向天线实现跨楼宇远距离点对点桥接；无线控制器（AC）则负责对园区内大量瘦 AP 进行统一认证、信道自动调优与负载均衡。"),
        ],
        insert_before_idx=11,
    )

    # [12]..[19]: 名词解释
    terms = {
        12: "载波侦听多路访问/冲突检测（Carrier Sense Multiple Access with Collision Detection）。应用于传统有线以太网：发送前监听信道空闲，发送同时检测电压冲突；一旦检测到冲突立即停止发送并广播阻塞信号，随后按二进制指数退避算法等待随机时间重传，共享总线利用率随负载升高而下降。",
        13: "载波侦听多路访问/冲突避免（Carrier Sense Multiple Access with Collision Avoidance）。应用于 IEEE 802.11 无线网络：由于无线电半双工特性与“隐藏终端”问题难以边发边检冲突，故采用物理/虚拟载波侦听（NAV）、帧间间隔（DIFS/SIFS）、随机退避计数及可选 RTS/CTS 预约机制来避免冲突，并依赖接收端返回 ACK 确认帧保证可靠传输。",
        14: "1999 年发布的无线局域网标准，工作在 5 GHz 频段，采用 OFDM 调制技术，最高物理层速率 54 Mbps；信道资源丰富且非重叠信道多、受常见家电干扰少，但高频信号绕射和穿墙能力较弱，单 AP 覆盖半径相对较小，与 2.4 GHz 的 802.11b 不兼容。",
        15: "1999 年发布，工作在 2.4 GHz ISM 频段，采用 DSSS（直接序列扩频）与 CCK 调制，最高速率 11 Mbps（向下支持 5.5/2/1 Mbps）；穿透能力强、覆盖范围广，但 2.4 GHz 非重叠信道少，易受蓝牙、微波炉等同频设备干扰。",
        16: "2003 年发布，工作在 2.4 GHz 频段，引入 OFDM 调制将最高物理速率提升至 54 Mbps，同时向下兼容 802.11b 设备，兼具较高带宽与良好兼容性，是早期无线路由器最普及的标准之一。",
        17: "无线接入点（Access Point），是基础结构型无线局域网（BSS）的中心枢纽节点，周期性广播 Beacon 信标帧宣告 SSID、信道与加密能力，负责终端（STA）的身份认证/关联，并在无线链路与有线网络之间转发二层数据帧。",
        18: "媒体访问控制地址，长度 48 bit（6 字节，通常写成 6 组十六进制数，如 02:00:00:00:00:00）。前 24 bit 为 OUI 厂商标识，后 24 bit 由厂商分配，用于在数据链路层唯一标识无线接口；在 802.11 基础结构模式中，AP 的 MAC 地址即作为该 BSS 的 BSSID。",
        19: "传输半径是指无线信号到达接收端时信噪比仍满足正确解调门限的最大通信距离；干扰半径是指信号虽已衰减到无法被正确解码、但仍足以抬高底噪并破坏附近其他链路正常接收的距离。通常干扰半径大于传输半径（约为传输半径的 1.5～2 倍），这是无线网络同频干扰和隐藏终端问题的物理成因。",
    }
    for idx, ans in terms.items():
        fill_term_line(orig_paras[idx], ans)

    # [21]: 第3题 拓扑、IP 与主要参数截图
    write_answer_blocks(
        doc,
        orig_paras,
        21,
        [
            ("text", "本实验搭建标准基础结构模式（Infrastructure BSS）小型无线局域网，由 1 台无线 AP（wlan0）与 1 台隔离在网络命名空间 sta1 内的无线终端（wlan1）组成，并启用虚拟监控接口 hwsim0 进行 802.11 帧级捕获。逻辑拓扑及 IP 地址规划如下："),
            ("code",
             "[无线接入点 AP: hostapd / wlan0]                [无线终端 STA: netns sta1 / wlan1]\n"
             "  SSID : YNU-161-Lab1                              模式 : Managed (wpa_supplicant)\n"
             "  BSSID: 02:00:00:00:00:00  <=== 2.4GHz Ch.6 ===>  MAC  : 02:00:00:00:01:00\n"
             "  IP   : 192.168.161.1/24      (2437 MHz, 802.11g) IP   : 192.168.161.10/24\n"
             "                         |\n"
             "             [监控接口 hwsim0] ---> tcpdump / Wireshark 802.11 抓包解析"),
            ("text", "主要无线配置参数：工作模式为 Master（AP）/ Managed（STA），频段 2.4 GHz（hw_mode=g），中心信道 Channel 6（2437 MHz），Beacon 信标间隔 100 TU（102.4 ms），AP 网关 IP 192.168.161.1/24，STA 终端 IP 192.168.161.10/24。虚拟无线接口与命名空间隔离状态如图 1-3 所示。"),
            ("fig", "exp1/01-wifi-interfaces.png", "图 1-3  mac80211_hwsim 虚拟无线接口与 sta1 网络命名空间配置截图"),
        ],
        insert_before_idx=22,
    )

    # [23]: 第4题 搭建步骤与细节
    write_answer_blocks(
        doc,
        orig_paras,
        23,
        [
            ("item", "步骤一（加载无线驱动并隔离客户端接口）：", "执行 sudo modprobe mac80211_hwsim radios=3 创建 3 块虚拟无线网卡；使用 nmcli 将 wlan0/wlan1 设为非托管状态防止后台自动配置冲突；创建网络命名空间 sta1，并将 wlan1 所属物理射频 phy1 移入 sta1（iw phy phy1 set netns name sta1），构建物理隔离的无线客户端环境。"),
            ("item", "步骤二（配置并启动无线 AP）：", "编写 hostapd_exp1.conf，指定 interface=wlan0、driver=nl80211、ssid=YNU-161-Lab1、hw_mode=g、channel=6、beacon_int=100、auth_algs=1；启动 hostapd 使 wlan0 进入 AP 状态并广播信标，随后配置 IP 192.168.161.1/24 并拉起接口。"),
            ("item", "步骤三（配置 STA 关联认证）：", "编写 wpa_supplicant 配置文件指定目标 SSID 为 YNU-161-Lab1（key_mgmt=NONE），在命名空间 sta1 内运行 wpa_supplicant -B -i wlan1 完成扫描、认证与关联，随后为 wlan1 配置同网段 IP 192.168.161.10/24。"),
            ("item", "步骤四（链路状态与三层连通性验证）：", "执行 ip netns exec sta1 iw dev wlan1 link 确认终端已成功关联至 BSSID 02:00:00:00:00:00（SSID: YNU-161-Lab1，freq: 2437），再执行 ping -c 3 192.168.161.1 验证往返时延正常、0% 丢包，结果如图 1-4 所示。"),
            ("fig", "exp1/02-ap-sta-setup.png", "图 1-4  hostapd AP 参数配置、STA 关联状态及 Ping 连通性验证截图"),
        ],
        insert_before_idx=24,
    )

    # [25]: 第5题 Beacon 报文与信道设置注意事项
    write_answer_blocks(
        doc,
        orig_paras,
        25,
        [
            ("text", "首先使用外置实体无线网卡 MT7612U 通过 hostapd 在 2.4 GHz 信道 6 启动独立测试热点 YNU-161-RealAP，并基于同射频下的监听子接口 mon0 按本机 MAC（90:de:80:de:fd:89）定向过滤捕获物理空口发出的 Beacon 帧（如图 1-5 所示），再导入 Wireshark 进行字段剖析（如图 1-6 所示）。"),
            ("fig", "exp1/00c-real-nic-ap-beacon.png", "图 1-5  实体网卡 MT7612U 启用 AP 模式（YNU-161-RealAP）并捕获自身 Beacon 帧"),
            ("fig", "exp1/00d-real-wireshark-beacon.png", "图 1-6  Wireshark 展示实体网卡发出的真实 802.11 Beacon 帧与 Radiotap 信息"),
            ("text", "同时在虚拟无线环境 hwsim0 中使用 tcpdump 抓包保存为 exp1_beacon.pcap，在 Wireshark 中输入显示过滤器 wlan.fc.type_subtype == 0x08 筛选管理帧中的 Beacon 信标帧（共捕获 70 帧，如图 1-7 所示）。展开 IEEE 802.11 wireless management 层可清晰解析出核心字段：（1）Frame Control 表明 Type=Management、Subtype=Beacon，源地址与 BSSID 均为 02:00:00:00:00:00（实体环境为 90:de:80:de:fd:89），目的地址为广播 ff:ff:ff:ff:ff:ff；（2）Fixed Parameters 包含 Timestamp、Beacon Interval（0.102400 s）以及 Capability Information（ESS 模式标志）；（3）Tagged Parameters 包含 SSID Parameter Set（YNU-161-Lab1 / YNU-161-RealAP）、Supported Rates 支持速率集以及 DS Parameter Set（Current Channel: 6）。"),
            ("fig", "exp1/03-wireshark-beacon.png", "图 1-7  Wireshark 捕获虚拟环境 IEEE 802.11 Beacon 报文及字段对照截图"),
            ("text", "结合 Beacon 报文进行频率段与信道设置时应注意：（1）在 2.4 GHz 频段中仅有 1、6、11 为互不重叠信道，多 AP 部署务必错开选用 1/6/11，避免选用 2、3、4 等相邻重叠信道产生邻频干扰；（2）部署前应先扫描周边 Beacon 帧统计各信道占用与信号强度，选择空闲信道；（3）高密高带宽场景优先使用 5 GHz 频段以获得更多非重叠信道，并适当调节发射功率降低同频干扰。"),
        ],
        insert_before_idx=26,
    )

    # [28],[30],[32],[34],[36]: 思考题
    write_answer_blocks(
        doc,
        orig_paras,
        28,
        [
            ("text", "常见无线网络设备包括无线路由器、无线接入点（AP）、无线网卡、无线控制器（AC）、无线网桥、蓝牙/ZigBee 协调器以及蜂窝通信基站等。按网络规模与用途，常见的三种无线网络类型特点如下："),
            ("item", "（1）WLAN（无线局域网，以 Wi-Fi 为代表）：", "采用以 AP 为中心的星型基础结构拓扑（BSS/ESS）；节点包含 AP、AC 与 STA 终端；主要提供中高速宽带无线局域接入与有线网桥接；典型应用于家庭、校园教室、办公楼和公共热点高速上网。"),
            ("item", "（2）WPAN（无线个域网，以蓝牙、ZigBee 为代表）：", "采用点对点、星型或微微网（Piconet）拓扑；节点由主控协调器与低功耗外设/传感器组成；主要功能是短距离（数米至十余米）低功耗设备互联与传感控制；典型应用于无线耳机、可穿戴设备、智能家居传感网。"),
            ("item", "（3）无线自组网（Ad-Hoc / Mesh）：", "采用去中心化网状/多跳对等拓扑；所有节点地位平等，兼具终端通信与路由转发双重功能；主要功能是在无固定基础设施环境下自组织多跳通信与高容灾组网；典型应用于应急救灾、野外勘探、车联网及军事通信。"),
        ],
        insert_before_idx=29,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        30,
        [
            ("text", "传统有线网络 OSI 七层模型自底向上各层功能与代表性协议如下："),
            ("item", "1）物理层（Physical Layer）：", "定义传输介质的电气、机械与光学特性及比特流透明传输，代表协议有 IEEE 802.3 以太网物理标准、RS-232；"),
            ("item", "2）数据链路层（Data Link Layer）：", "负责成帧、MAC 物理寻址、介质访问控制与差错校验，代表协议有 Ethernet（CSMA/CD）、PPP、ARP、IEEE 802.1Q；"),
            ("item", "3）网络层（Network Layer）：", "实现逻辑寻址（IP）、路由选择与分组跨网转发，代表协议有 IPv4、IPv6、ICMP、OSPF、BGP；"),
            ("item", "4）传输层（Transport Layer）：", "提供端到端进程通信、端口复用与可靠/高效传输控制，代表协议有 TCP、UDP、SCTP；"),
            ("item", "5）会话层（Session Layer）：", "建立、维护、同步与终止通信双方会话状态，代表协议有 RPC、NetBIOS、PPTP；"),
            ("item", "6）表示层（Presentation Layer）：", "完成数据格式转换、字符编码、压缩及加密表示，代表协议有 TLS/SSL（常协同传输层）、ASN.1、MIME；"),
            ("item", "7）应用层（Application Layer）：", "直接面向用户应用进程提供网络服务接口，代表协议有 HTTP/HTTPS、DNS、SMTP、FTP、SSH。"),
        ],
        insert_before_idx=31,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        32,
        [
            ("text", "无线网络协议栈在网络层及以上与有线 TCP/IP 协议栈保持兼容（同样运行 IP、TCP/UDP、HTTP 等），核心区别集中在物理层与数据链路层："),
            ("item", "1）物理层（PHY，含 PLCP 汇聚子层与 PMD 介质相关子层）：", "负责无线频段射频调制解调（DSSS、OFDM、OFDMA、MIMO）与前导码封装，关键协议包括 IEEE 802.11a/b/g/n/ac/ax；"),
            ("item", "2）数据链路层 MAC 子层与 LLC 子层：", "MAC 子层采用 CSMA/CA（DCF）、RTS/CTS 预约、ACK 确认以及 Beacon/Probe/Auth/Assoc 管理帧机制，并集成 WPA2（AES-CCMP）/WPA3（SAE+PMF）安全加密；LLC 子层（IEEE 802.2）向上屏蔽有线与无线 MAC 差异；"),
            ("item", "3）网络层、传输层与应用层：", "分别完成 IP 寻址与移动接入（DHCP/IPv4/IPv6）、端到端传输（TCP/UDP）及各类上层业务应用。"),
        ],
        insert_before_idx=33,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        34,
        [
            ("text", "信道是将连续无线频谱按固定中心频率步长划分出的逻辑通道，而非重叠信道是指彼此占用频谱范围互不交叠的信道组合。在 2.4 GHz ISM 频段（2.400～2.4835 GHz）中，我国开放 1～13 号信道，相邻信道中心频率仅间隔 5 MHz（如 Ch.1 为 2412 MHz，Ch.2 为 2417 MHz，Ch.6 为 2437 MHz，Ch.11 为 2462 MHz），但单个 802.11b/g 信号实际占用约 20～22 MHz 带宽。因此相邻信道存在大面积频谱交叠，同时使用会产生严重邻频干扰；只有当中心频率间隔 ≥ 25 MHz（信道号相差 ≥ 5）时才互不重叠，故 2.4 GHz 下典型非重叠信道组合为 1、6、11。"),
        ],
        insert_before_idx=35,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        36,
        [
            ("text", "实验中使用的普通无线路由器/AP 采用全向天线（Omnidirectional Antenna），在水平面 360° 均匀辐射信号以覆盖周边多方向终端（定向天线则将能量集中于单一方向，适合远距离点对点桥接）。"),
            ("text", "若两个不同的无线设备设置相同的频率和信道，且距离不超过 1 米，实验中必然产生严重干扰，原因如下：（1）同频竞争与冲突：双方共享同一 20 MHz 频谱，CSMA/CA 机制迫使双方交替退避竞争空口时间，吞吐量显著下降；（2）近场高功率阻塞：相距不足 1 米时接收信号功率过强，易使对方接收机前端低噪声放大器趋于饱和，引起底噪抬高与解调丢包；（3）管理帧冗余开销：两台 AP 在同信道高频广播 Beacon 帧进一步占用信道带宽。"),
        ],
        insert_before_idx=37,
    )

    out_path = os.path.join(OUT_DIR, "实验1_无线基础设备的了解与认知_20241120161_廖川缘.docx")
    apply_question_spacing(orig_paras)
    doc.save(out_path)
    print("Saved:", out_path)


def build_exp2():
    doc = docx.Document(os.path.join(TPL_DIR, "exp2.docx"))
    fill_student_info(doc)
    orig_paras = list(doc.paragraphs)

    # [10]: 攻击方式与环境
    write_answer_blocks(
        doc,
        orig_paras,
        10,
        [
            ("text", "本实验选择“开放式无加密无线网络下的被动流量嗅探与明文凭据捕获”作为攻击模拟场景。由于无线电波在自由空间中广播传播，当热点未启用链路层加密（Open System）且上层业务采用明文 HTTP 时，信号覆盖范围内的任意监听节点均可通过监听模式被动捕获空口数据帧并还原敏感信息（实验全程在隔离本地虚拟环境中开展，严格遵守网络安全相关法律法规）。"),
            ("item", "实验设备与软件部署：", "在 SEED Ubuntu 20.04 虚拟机中利用 mac80211_hwsim 构建隔离无线拓扑：wlan0 由 hostapd 模拟开放式无线 AP（SSID=YNU-161-OpenWiFi，信道 6，IP=192.168.161.1/24），同机启动 Python 测试登录 Web 服务（192.168.161.1:8080/login）；wlan1 隔离在网络命名空间 sta1 内，由 wpa_supplicant 模拟接入客户端（IP=192.168.161.10/24）；监控接口 hwsim0 运行 tcpdump 抓取空口 802.11 帧保存为 .pcap 文件，交由 tshark 与 Wireshark 进行协议还原分析。"),
        ],
        insert_before_idx=11,
    )

    # [12]..[18]: 名词解释
    terms = {
        12: "验证通信双方身份合法性的过程。在无线局域网中包括 802.11 基础链路层开放/共享密钥认证，以及 WPA/WPA2/WPA3 中基于预共享密钥（PSK）、SAE 或 802.1X/EAP 认证服务器的双向身份鉴别。",
        13: "利用密码算法与密钥将明文数据变换为密文以防止未授权窃听的过程，在无线网络中用于保障空口数据帧的机密性（典型算法如 AES-CCMP、GCMP）。",
        14: "有线等效保密（Wired Equivalent Privacy），IEEE 802.11 最早的加密标准，使用 RC4 流密码与 24 位 IV。因短 IV 易碰撞、密钥静态共享及线性 CRC-32 易遭篡改，现已彻底淘汰。",
        15: "Wi-Fi 保护访问协议。WPA 作为过渡标准引入 TKIP 与 Michael MIC；WPA2（IEEE 802.11i）全面采用高强度 AES-CCMP 加密及四次握手动态密钥派生机制，是目前主流无线安全协议。",
        16: "可扩展认证协议（Extensible Authentication Protocol），是一种支持多种认证方式（如 EAP-TLS、PEAP）的通用认证框架，在企业级 802.1X 无线网络中用于客户端与 RADIUS 服务器之间的认证交互。",
        17: "服务集标识符（Service Set Identifier），用于区分不同无线局域网的可读名称（如本实验的 YNU-161-OpenWiFi）；ESSID 指多台 AP 组成扩展服务集并支持漫游时共享的统一无线网络名称。",
        18: "基本服务集标识符（Basic Service Set Identifier），在基础结构模式中即为无线 AP 射频接口的 48 位 MAC 地址（本实验为 02:00:00:00:00:00），用于在链路层唯一标识特定 AP。",
    }
    for idx, ans in terms.items():
        fill_term_line(orig_paras[idx], ans)

    # [20]: 关键步骤与截图
    write_answer_blocks(
        doc,
        orig_paras,
        20,
        [
            ("item", "步骤一（启动开放无线热点与 HTTP 测试服务）：", "配置 hostapd 启动无加密热点 YNU-161-OpenWiFi（192.168.161.1/24），并在 192.168.161.1:8080 启动本地模拟登录站点。"),
            ("item", "步骤二（开启无线空口监听抓包）：", "激活虚拟监控接口 hwsim0，运行 sudo tcpdump -i hwsim0 -U -w - > /tmp/exp2_http_sniff.pcap，持续记录经过 2.4GHz 信道 6 的全部 802.11 数据帧。"),
            ("item", "步骤三（模拟终端接入并提交明文登录请求）：", "在命名空间 sta1 中运行 wpa_supplicant 连接 YNU-161-OpenWiFi 并配置 IP 192.168.161.10/24，随后向 http://192.168.161.1:8080/login 发送携带用户名和口令参数的 HTTP POST 登录请求。"),
            ("item", "步骤四（命令行初筛捕获结果）：", "停止抓包并保存至 ~/161/wireless/exp2/exp2_http_sniff.pcap，执行 tshark -r exp2_http_sniff.pcap -Y 'http.request.method == POST'，可准确检出第 21 号帧（源 192.168.161.10 -> 目的 192.168.161.1，请求路径 /login），如图 2-1 所示。"),
            ("fig", "exp2/01-attack-env-capture.png", "图 2-1  开放式无线抓包文件验证与 tshark 筛选 HTTP POST 登录请求截图"),
        ],
        insert_before_idx=21,
    )

    # [22]: 导入 Wireshark 分析截图与字段标记
    write_answer_blocks(
        doc,
        orig_paras,
        22,
        [
            ("text", "将捕获的 exp2_http_sniff.pcap 导入 Wireshark，设置显示过滤条件 http.request.method == \"POST\" 定位第 21 号报文（如图 2-2 所示）。从协议详情窗格自顶向下可标记出以下关键明文泄露特征：（1）Radiotap Header 与 802.11 radio information 显示该帧捕获自 2437 MHz（Channel 6）；（2）IEEE 802.11 Data 头部显示源 MAC 02:00:00:00:01:00、目的 MAC/BSSID 02:00:00:00:00:00，标志位 Protected=0 表明链路层未加密；（3）IPv4 与 TCP 层显示 192.168.161.10 -> 192.168.161.1:8080；（4）HTTP 与 HTML Form URL Encoded 层将 POST /login 请求参数（用户名及测试口令）直接以明文形式完整暴露在解析树与下方十六进制字节窗格中。"),
            ("fig", "exp2/02-wireshark-http-creds.png", "图 2-2  Wireshark 解析开放式无线网捕获的明文 HTTP POST 登录报文截图"),
        ],
        insert_before_idx=23,
    )

    # [24]: 工作原理
    write_answer_blocks(
        doc,
        orig_paras,
        24,
        [
            ("text", "Sniffer / Wireshark 的工作原理可分为网卡配置、嗅探条件与核心功能三部分：（1）网卡配置：有线环境下需开启网卡混杂模式（Promiscuous Mode），无线环境下则必须将无线网卡切换为监听模式（Monitor Mode），绕过硬件 MAC 地址过滤以接收空口全部原始 802.11 帧；（2）嗅探条件：监听主机须位于目标无线电波覆盖范围内、与目标 AP 锁定同一频段和信道，并具备系统抓包权限（如 root 或 CAP_NET_RAW）；（3）基本功能：借助底层 libpcap/Npcap 驱动和 BPF 包过滤规则捕获数据帧并存储为 .pcap 文件，利用内置多协议解析器（Dissector）对各层头部与载荷逐层解码，支持条件过滤、TCP/HTTP 会话流重组及流量统计分析。"),
        ],
        insert_before_idx=25,
    )

    # [27],[29],[31],[33]: 思考题
    write_answer_blocks(
        doc,
        orig_paras,
        27,
        [
            ("text", "在 WPA/WPA2 中，认证常见手段分为两类：（1）个人预共享密钥模式（PSK）：终端与 AP 基于共享口令和 SSID 经 PBKDF2-HMAC-SHA1 派生 PMK，再通过 EAPOL 四次握手双向校验 MIC 完成身份认证；（2）企业级 802.1X/EAP 模式：AP 作为认证器将终端 EAP 报文转发至 RADIUS 服务器，实现基于数字证书（EAP-TLS）或安全隧道口令（PEAP）的强认证。加密手段方面，WPA 采用 TKIP+RC4，而 WPA2 采用基于 AES 的 CCMP（提供强机密性与完整性校验）。"),
            ("text", "提高 Wi-Fi 认证安全的主要措施：（1）升级至 WPA3-SAE 并强制启用管理帧保护（PMF, IEEE 802.11w），通过 Dragonfly 零知识握手彻底消除离线字典分析风险；（2）在企业/校园场景部署 802.1X/EAP-TLS 双向数字证书认证替代静态共享口令。"),
        ],
        insert_before_idx=28,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        29,
        [
            ("text", "有线网络与无线网络中使用 Sniffer/Wireshark 的主要区别体现在四方面：（1）介质与范围不同：交换式有线网存在端口隔离，通常仅能捕获本机流量（需端口镜像才可跨端口监听），而无线信道处于共享空口广播状态，信号覆盖范围内无需物理接入即可被动截获同信道全部帧；（2）网卡模式不同：有线使用混杂模式，无线使用监听（Monitor）模式且需指定信道；（3）帧结构不同：无线捕获帧包含 IEEE 802.11 管理/控制/数据帧及 Radiotap 射频信息头（信道、RSSI 等），有线则为标准 802.3 以太网帧；（4）加密影响不同：无线若开启 WPA2/WPA3 加密，空口数据帧密文不可直接解析，需配合握手帧与合法密钥才可解密。"),
        ],
        insert_before_idx=30,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        31,
        [
            ("text", "其他无线设备接入该路由器时，捕获到的管理帧（Beacon、Probe Response、Association Response）及基础三层帧（ARP、DHCP）会提供如下路由器信息：（1）无线标识信息：热点名称 SSID、路由器无线接口 MAC（BSSID，结合前 3 字节 OUI 可识别硬件厂商）；（2）射频参数信息：工作频段、当前信道（如 Ch.6 / 2437 MHz）、带宽、支持速率集与 Beacon 周期；（3）安全策略信息：RSN/WPA 元素声明的认证方式（Open/PSK/SAE/802.1X）、加密套件（TKIP/CCMP/GCMP）及 PMF 开关状态；（4）三层网络信息：路由器网关 IP（如 192.168.161.1）、子网掩码、DHCP 地址池及 DNS 配置等。"),
        ],
        insert_before_idx=32,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        33,
        [
            ("item", "1）启用强链路层无线加密：", "禁止使用开放式无加密热点，至少配置 WPA2-Personal（AES-CCMP）并优先升级至 WPA3-SAE，使每台终端与 AP 间拥有独立动态会话密钥（PTK），防止空口流量被旁路嗅探还原。"),
            ("item", "2）全站强制启用端到端传输加密（HTTPS/TLS 1.3）：", "所有登录认证与敏感业务必须走 HTTPS 并开启 HSTS，即使处于不可信公共 Wi-Fi 下，账号密码也以密文形式传输。"),
            ("item", "3）公共无线环境下叠加 VPN 加密隧道：", "接入外部未知热点时启用 WireGuard/IPSec/OpenVPN 等加密隧道对全部网络流量二次加密封装。"),
        ],
        insert_before_idx=34,
    )

    out_path = os.path.join(OUT_DIR, "实验2_无线攻击与协议安全分析_20241120161_廖川缘.docx")
    apply_question_spacing(orig_paras)
    doc.save(out_path)
    print("Saved:", out_path)


def build_exp3():
    doc = docx.Document(os.path.join(TPL_DIR, "exp3.docx"))
    fill_student_info(doc)
    orig_paras = list(doc.paragraphs)

    # [10]: AirSnort 原理与 Snort 对比 + Snort 环境截图
    write_answer_blocks(
        doc,
        orig_paras,
        10,
        [
            ("text", "AirSnort 是一款早期针对 IEEE 802.11 WEP 协议的无线安全分析工具。其实现原理是：将无线网卡切换至监听模式（Monitor Mode），被动采集目标无线网络中大量使用 RC4 加密传输的 802.11 数据帧，从中筛选存在密码学偏差的弱初始化向量（Weak IV，基于 Fluhrer-Mantin-Shamir 即 FMS 算法），当收集到足够数量样本后通过统计投票逐步推导出 WEP 共享密钥。"),
            ("text", "按照实验要求（“除 AirSnort 外可以选择其他合适的 IDS 进行实践”），本实验选用功能更完备的开源入侵检测系统 Snort 进行实践。两者对比如下：（1）功能定位：AirSnort 仅针对已淘汰 WEP 协议做弱 IV 密钥恢复，不具备通用攻击特征检测与阻断能力；Snort 是经典网络入侵检测/防御系统（NIDS/NIPS），由数据包嗅探器、预处理器、推理/检测引擎、特征规则库与告警输出模块构成，可实时检测扫描、DoS、注入与异常报文；（2）适用范围：AirSnort 仅限早期 WEP 无线链路；Snort 既可用于有线网，也可部署于无线 AP 汇聚侧接口（如本实验 wlan0）对无线接入流量实施实时入侵检测。"),
            ("text", "本实验在 SEED Ubuntu 20.04 虚拟机中检查了已安装的 Snort 2.9.7.0 GRE 版本及其位于 /etc/snort/rules/ 下的内置社区规则集（含 attack-responses.rules、backdoor.rules、community-dos.rules 等），如图 3-1 所示。"),
            ("fig", "exp3/02-snort-env-rules.png", "图 3-1  SEED 虚拟机中 Snort IDS 版本及内置规则库目录截图"),
        ],
        insert_before_idx=11,
    )

    # [12]: 网卡工作模式
    write_answer_blocks(
        doc,
        orig_paras,
        12,
        [
            ("text", "无线网卡常见工作模式主要有五种：（1）Managed（客户端模式）：普通终端默认模式，仅关联指定 AP 并接收发往本机 MAC 或广播/组播的数据帧；（2）Master（AP 模式）：使网卡充当无线接入点（如本实验 wlan0），广播 Beacon 帧并管理终端接入；（3）Ad-Hoc / IBSS（对等模式）：终端不经过 AP 直接点对点自组网通信；（4）Promiscuous（混杂模式）：关闭 MAC 地址过滤以接收同一已关联网段内的全部数据帧，但无法捕获未关联网络帧及 802.11 管理/控制帧；（5）Monitor（监听模式）：无线网卡专用模式，无需关联任何 AP 即可被动捕获当前信道上的全部原始 IEEE 802.11 管理帧、控制帧与数据帧（含 Radiotap 头及明文 IV 字段）。"),
            ("text", "为保证 AirSnort（以及无线抓包分析工具）正常工作，必须保证无线网卡工作在 Monitor（监听）模式之下，才能在不加入目标 BSS 的前提下完整获取包含 IV 字段的原始 802.11 帧头。本实验使用外置实体无线网卡 MT7612U 实测了从 Managed 模式切换至 Monitor 模式（并指定信道 Ch.6 / 2437 MHz）再恢复为 Managed 模式的完整操作流程，如图 3-2 所示。"),
            ("fig", "exp3/00-real-nic-monitor-mode.png", "图 3-2  实体外置无线网卡 MT7612U 切换 Monitor 监听模式与恢复 Managed 模式实测截图"),
        ],
        insert_before_idx=13,
    )

    # [14]: AirSnort 恢复密钥过程
    write_answer_blocks(
        doc,
        orig_paras,
        14,
        [
            ("text", "从协议分析原理上，AirSnort 恢复早期 WEP 无线密钥的基本方法与过程分四步：（1）设置监听：将支持监听模式的无线网卡锁定至目标 AP 工作信道；（2）被动收集数据包：持续捕获目标 BSSID 的加密数据帧，提取帧头部的 24 位明文 IV 以及首个密文字节（因 802.2 LLC SNAP 头部首字节恒为 0xAA，与首字节密文异或即可反推出密钥流首字节）；（3）筛选 FMS 弱 IV：过滤出形如 (B+3, 255, X) 的弱初始化向量，这类 IV 会使密钥流首字节对真实密钥字节 B 呈现明显统计偏差；（4）统计恢复密钥：当收集到数百万个加密帧（含数千个有效弱 IV）后，对各字节候选值进行统计投票，逐字节恢复出 40 位或 104 位 WEP 密钥。现代无线网络已全面升级至 WPA2-AES/WPA3-SAE，已彻底根除该漏洞。"),
        ],
        insert_before_idx=15,
    )

    # [16]: 字典规则 + 高强度密码特征 + Snort IDS 实操截图
    write_answer_blocks(
        doc,
        orig_paras,
        16,
        [
            ("text", "在口令安全审计与强度测试中，常见字典生成工具（如 Crunch、CUPP、Hashcat 规则等）的生成模式可总结为四类：（1）字符集掩码穷举模式（按指定长度与字符集模板生成组合，如 8 位纯数字）；（2）社会工程学组合模式（围绕姓名拼音、学号、生日、手机号、机构简称拼接组合）；（3）词库变异规则模式（大小写转换、添加常见年份后缀或特殊符号、Leet 字符替换如 a->@、o->0）；（4）基于历史泄露口令统计的马尔可夫链/概率排序模式。"),
            ("text", "对应地，“高强度”密码应具备以下主要特征：（1）长度充足（建议 ≥12～16 位）；（2）字符集复杂（均匀混合大写字母、小写字母、数字及特殊符号）；（3）随机性强（不包含任何个人信息、常见词汇或键盘连续规律）；（4）独立不复用并定期轮换。"),
            ("text", "为完成无线网络 IDS 实战，本实验在无线 AP 主机编写了自定义规则文件 ~/161/wireless/exp3/local_161.rules，对流经无线接口 wlan0 的 ICMP 探测与 HTTP 访问流量进行实时检测；随后运行 snort -A console -q -c local_161.rules -i wlan0，并从无线终端 sta1（192.168.161.10）向 AP（192.168.161.1）发起 ICMP Ping 探测。如图 3-3 所示，Snort 推理引擎成功匹配规则 sid:1000161，在控制台实时输出了 4 条精准告警日志。"),
            ("fig", "exp3/01-snort-ids-rules.png", "图 3-3  自定义 Snort IDS 规则及无线 AP 接口实时告警验证截图"),
        ],
        insert_before_idx=17,
    )

    # [19],[21],[23]: 思考题
    write_answer_blocks(
        doc,
        orig_paras,
        19,
        [
            ("text", "AirSnort 的主要优点包括：（1）完全被动监听、隐蔽性强：工作时不向无线信道主动发送或注入任何探测/伪造数据包，不干扰正常无线通信，也不易触发主动防御告警；（2）轻量开源、自动化程度高：提供直观界面自动识别周边 AP、分类统计普通加密帧与弱 IV 帧数量；（3）教学与安全评估意义显著：直观验证了 WEP 协议弱 IV 缺陷，促进无线网络向更安全的 WPA2/WPA3 演进。"),
        ],
        insert_before_idx=20,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        21,
        [
            ("text", "在评估 IDS 系统性能时，基于混淆矩阵定义四个基础量：TP（真正例，真实攻击被正确告警）、FN（假负例，真实攻击被漏报）、FP（假正例，正常流量被误报）、TN（真负例，正常流量被正确放行）。两个核心性能参数的具体含义与计算公式如下："),
            ("item", "1）漏报率（False Negative Rate, FNR）：", "指在所有真实发生的攻击事件中，未被 IDS 检出而漏放的比例。漏报会导致入侵逃逸，安全危害极高。计算方法：FNR = FN / (TP + FN) × 100%。"),
            ("item", "2）误报率（False Positive Rate, FPR）：", "指在所有正常网络流量中，被 IDS 错误判定为攻击并触发告警的比例。误报过高会造成“告警疲劳”并影响业务可用性。计算方法：FPR = FP / (FP + TN) × 100%。"),
        ],
        insert_before_idx=22,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        23,
        [
            ("text", "选取本实验 ~/161/wireless/exp3/local_161.rules 中的两条自定义 Snort 规则为例："),
            ("code",
             'alert icmp any any -> 192.168.161.1 any (msg:"YNU-161 IDS Alert: ICMP Ping to Wireless AP"; sid:1000161; rev:1;)\n'
             'alert tcp  any any -> 192.168.161.1 80  (msg:"YNU-161 IDS Alert: HTTP Request to AP"; sid:1000162; rev:1;)'),
            ("text", "每条 Snort 规则均由“规则头（Rule Header）”和括号内的“规则选项（Rule Options）”两部分组成：（1）规则头由 5 个字段构成：规则动作（alert 表示触发告警并记录，另支持 log/pass/drop）、协议类型（icmp/tcp）、源 IP 与源端口（any any 表示任意来源与端口）、方向操作符（-> 表示单向从源到目的，<> 表示双向）、目的 IP 与目的端口（192.168.161.1 any/80 指定受保护的无线 AP 网关及端口）；（2）规则选项置于括号内，以分号分隔键值对：msg 定义告警输出提示文本，sid 指定全局唯一规则编号（本地自定义规则通常取 ≥1000000），rev 标识规则修订版本号，实际生产规则还可叠加 content、pcre、threshold 等深度特征匹配选项。"),
        ],
        insert_before_idx=None,
    )

    out_path = os.path.join(OUT_DIR, "实验3_无线安全工具与IDS防御实践_20241120161_廖川缘.docx")
    apply_question_spacing(orig_paras)
    doc.save(out_path)
    print("Saved:", out_path)


def build_exp4():
    doc = docx.Document(os.path.join(TPL_DIR, "exp4.docx"))
    fill_student_info(doc)
    orig_paras = list(doc.paragraphs)

    # [10]: WPA/WPA2 协议内容及认证工作过程 + Wireshark 四次握手截图
    write_answer_blocks(
        doc,
        orig_paras,
        10,
        [
            ("text", "WPA（Wi-Fi Protected Access）与 WPA2（IEEE 802.11i）是为替代存在严重缺陷的 WEP 而制定的无线安全协议体系。WPA2 分为个人模式（WPA2-PSK）与企业模式（WPA2-Enterprise/802.1X），核心采用基于 AES 的 CCMP 算法提供高强度机密性与完整性保护，利用 48 位分组号（PN）防御重放攻击，并通过动态密钥分层管理保证每次会话密钥唯一。"),
            ("text", "WPA2-PSK 认证与密钥协商工作过程分两阶段：（1）主密钥派生：AP 与终端（STA）分别以预共享口令和 SSID 为输入，经 PBKDF2-HMAC-SHA1 算法 4096 次迭代生成 256 位成对主密钥 PMK；（2）EAPOL 四次握手（4-Way Handshake）：Message 1 中 AP 发送随机数 ANonce 给 STA，STA 结合自身 SNonce、双方 MAC 与 PMK 派生出成对临时密钥 PTK（含 KCK/KEK/TK）；Message 2 中 STA 将 SNonce 及用 KCK 计算的 MIC 发给 AP 校验；Message 3 中 AP 验证通过后发送加密组临时密钥 GTK 与 MIC 通知安装密钥；Message 4 中 STA 返回确认帧完成密钥安装，随后全部数据帧均使用 AES-CCMP 加密传输。"),
            ("text", "本实验在 SEED 虚拟机中配置 hostapd 启动 WPA2-PSK 热点 YNU-161-WPA2 并使 sta1 终端接入，通过 hwsim0 抓包保存为 exp4_wpa2.pcap。在 Wireshark 中过滤 eapol 可清晰看到第 70、72、74、76 号帧构成的完整四次握手交互，如图 4-1 所示。"),
            ("fig", "exp4/01-wpa2-handshake-wireshark.png", "图 4-1  Wireshark 捕获 WPA2-PSK 完整四次握手（EAPOL Message 1～4 of 4）截图"),
        ],
        insert_before_idx=11,
    )

    # [12]..[15]: 名词解释
    terms = {
        12: "初始向量（Initialization Vector），是在流密码或分组密码工作模式中引入的随机或递增初始参数，用于确保相同明文和相同密钥加密出不同密文。WEP 中 24 位 IV 过短导致密钥流复用漏洞，WPA2 改用 48 位分组号（PN）。",
        13: "循环冗余校验（Cyclic Redundancy Check），一种基于多项式除法的线性检错编码，用于检测数据链路层传输中的随机比特差错；因具备线性可预测性，无法替代密码学消息认证码（MIC/HMAC）防篡改。",
        14: "动态主机配置协议（Dynamic Host Configuration Protocol），基于 UDP 67/68 端口工作，负责在终端接入无线网络后自动分配 IP 地址、子网掩码、默认网关和 DNS 服务器等网络参数。",
        15: "地址解析协议（Address Resolution Protocol），用于在局域网内通过广播请求将已知的 IPv4 逻辑地址解析为对应的 48 位数据链路层 MAC 物理地址。",
    }
    for idx, ans in terms.items():
        fill_term_line(orig_paras[idx], ans)

    # [17]: 字典作用与效果验证
    write_answer_blocks(
        doc,
        orig_paras,
        17,
        [
            ("text", "在 WPA/WPA2-PSK 安全体系中，AES-CCMP 加密算法本身没有统计泄露漏洞，但 EAPOL 四次握手中的 SSID、AP/STA MAC 地址、ANonce、SNonce 以及 Message 2 中的 MIC 均在空口明文可见。因此，字典在口令安全性分析中的作用就是提供候选口令集合：审计或评估工具遍历字典中的每个候选口令，结合捕获参数离线执行 PBKDF2 与 PTK/MIC 计算，并与握手帧中的真实 MIC 进行比对。"),
            ("text", "字典覆盖率与口令复杂度直接决定验证效果：若目标采用弱口令（如 8 位纯数字，空间仅 10^8）或常见社会工程学词典口令，一旦命中字典即可被离线识别；反之，若采用 16 位混合大小写字母、数字与特殊符号的随机强口令（空间约 94^16 ≈ 3.7×10^31），结合 PBKDF2 的 4096 次 SHA-1 迭代计算开销，字典命中率趋近于零，能有效抵御离线字典分析。"),
        ],
        insert_before_idx=18,
    )

    # [19]: WPA/WPA2 安全分析标准过程
    write_answer_blocks(
        doc,
        orig_paras,
        19,
        [
            ("text", "需要说明的是，AirSnort 仅支持早期 WEP 协议的弱 IV 统计恢复，无法用于分析 WPA/WPA2。针对 WPA/WPA2 加密信号的规范安全审计与协议分析过程包括四步：（1）无线监听配置：将无线网卡切换为 Monitor 模式并锁定目标 AP 信道；（2）捕获四次握手帧：被动等待终端重连，捕获包含目标 SSID、BSSID 及完整 EAPOL Message 1～4（至少 M1+M2 或 M2+M3）的 .pcap 文件（如本实验的 exp4_wpa2.pcap）；（3）协议字段校验：利用 Wireshark/tshark 核验 Key Replay Counter、ANonce/SNonce 与 Key MIC 的完整性；（4）授权口令强度评估：在授权测试范围内结合口令字典检验是否存在弱口令风险，进而指导管理员及时加固密钥或迁移至更强协议。"),
        ],
        insert_before_idx=20,
    )

    # [21]: WPA3 对比实验与结论
    write_answer_blocks(
        doc,
        orig_paras,
        21,
        [
            ("text", "为验证 WPA3 协议的安全性提升，本实验在 SEED 虚拟机中将 hostapd 与 wpa_supplicant 配置为纯 WPA3-Personal 模式（wpa_key_mgmt=SAE、ieee80211w=2 强制开启 PMF 管理帧保护、SSID=YNU-161-WPA3），通过 hwsim0 抓包保存为 exp4_wpa3.pcap，并使用 tshark 将 WPA2 与 WPA3 关键认证/握手帧进行对比（如图 4-2 所示）。"),
            ("fig", "exp4/02-wpa2-vs-wpa3-protocol.png", "图 4-2  WPA2-PSK 四次握手与 WPA3-SAE Dragonfly 认证帧 tshark 对比截图"),
            ("text", "由图 4-2 可见，WPA3 在 EAPOL 四次握手之前新增了 4 个基于椭圆曲线密码学的 802.11 Authentication 帧（第 64、66、68、70 号帧，对应 SAE Commit 双向交换与 SAE Confirm 双向确认）。结论如下：使用相同的离线字典工具对 WPA3-SAE 协议进行离线破解不能成功，在字典中仅添加密码部分片段也同样不能成功。原因在于：（1）WPA3-SAE 采用 Dragonfly 零知识对等认证，每次连接均通过随机临时标量与椭圆曲线点乘实时协商高熵 PMK，抓包数据不包含任何可用于离线比对候选口令的静态验证凭据，每次猜测必须在线交互且受 AP 限速锁定；（2）WPA3 具备前向安全性（Forward Secrecy），历史流量无法因后续口令泄露而被解密；（3）密码部分片段无法成功是因为 SAE 密码元素（PWE）生成与哈希运算具有强雪崩效应，哪怕相差一个字符，最终生成的曲线点与 Confirm 校验值也完全不同，不提供任何部分匹配线索。"),
        ],
        insert_before_idx=22,
    )

    # [24],[26],[28],[30]: 思考题
    write_answer_blocks(
        doc,
        orig_paras,
        24,
        [
            ("text", "WEP 协议中 RC4 算法存在三项主要安全隐患：（1）24 位 IV 空间过小（仅 2^24 种），高流量网络数小时内即发生 IV 重复，相同密钥流复用会导致密文异或直接暴露明文；（2）RC4 密钥调度算法存在 FMS 弱 IV 偏差，结合固定不变的静态 WEP 根密钥，被动收集数千个弱 IV 即可逐字节泄露密钥；（3）使用线性 CRC-32 作为完整性校验值（ICV），攻击者可在不知密钥的情况下按位篡改密文并同步修正 CRC。"),
            ("text", "解决隐患的方法与途径：（1）短期兼容过渡途径（WPA/TKIP）：将 IV 扩至 48 位序列号防重放、引入逐包混合密钥消除弱 IV 相关性，并用非线性 Michael MIC 替代 CRC-32；（2）根本彻底解决途径（WPA2/WPA3）：全面弃用 RC4 流密码，升级为 AES-CCMP/GCMP 认证加密算法配合动态密钥协商机制。"),
        ],
        insert_before_idx=25,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        26,
        [
            ("text", "结合本实验抓包分析，决定 WPA2-PSK 安全性的关键因素主要有四点：（1）预共享口令的长度与信息熵（核心因素，弱口令或常见词典口令风险最高）；（2）能否截获包含完整 ANonce、SNonce 与 MIC 的 EAPOL 四次握手报文；（3）PBKDF2-HMAC-SHA1 的 4096 次迭代计算开销与评估方的离线算力；（4）SSID 名称的唯一性（通用默认 SSID 易遭预计算彩虹表攻击，而自定义唯一 SSID 如 YNU-161-WPA2 可有效防范预计算表）。"),
        ],
        insert_before_idx=27,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        28,
        [
            ("item", "1）升级至 WPA3-SAE 并强制开启 PMF（IEEE 802.11w）：", "如本实验图 4-2 验证所示，启用 wpa_key_mgmt=SAE 与 ieee80211w=2 后，终端认证切换为 Dragonfly SAE Commit/Confirm 零知识握手且管理帧受到完整性保护，从协议层彻底阻断离线字典分析及伪造 Deauth 断网攻击。"),
            ("item", "2）部署企业级 802.1X + EAP-TLS 认证：", "为每位用户颁发独立数字证书并由 RADIUS 服务器认证，彻底消除共享静态口令单点泄露风险。"),
            ("item", "3）禁用 WPS 并配置高熵长密钥：", "关闭存在 PIN 码分段枚举漏洞的 WPS 功能，配合定期密钥轮换大幅提升无线接入安全性。"),
        ],
        insert_before_idx=29,
    )

    write_answer_blocks(
        doc,
        orig_paras,
        30,
        [
            ("text", "结合密钥安全分析，一个“强密钥”应满足以下四个条件：（1）长度充足：WPA2/WPA3 预共享密钥建议长度不少于 16 个字符（最高支持 63 字符），使暴力穷举在计算上不可行；（2）高复杂度与随机性：均匀混合大写字母、小写字母、数字与特殊符号，最好由密码学安全随机数生成器产生，确保信息熵高于 80 bit；（3）抗社工与字典预测：绝不包含姓名、生日、学号、手机号、单位简称、常见词汇或键盘连续序列；（4）唯一性与生命周期管理：不同网络与系统绝不复用同一密钥，人员变动或疑似泄露时及时轮换，并搭配自定义非默认 SSID 使用。"),
        ],
        insert_before_idx=31,
    )

    out_path = os.path.join(OUT_DIR, "实验4_WPA_WPA2与WPA3协议分析_20241120161_廖川缘.docx")
    apply_question_spacing(orig_paras)
    doc.save(out_path)
    print("Saved:", out_path)


if __name__ == "__main__":
    build_exp1()
    build_exp2()
    build_exp3()
    build_exp4()
    print("ALL 4 WIRELESS REPORTS REBUILT WITH ORIGINAL FORMAT!")
