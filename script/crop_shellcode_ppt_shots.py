# -*- coding: utf-8 -*-
"""
针对《汇编语言》期中汇报 PPT 制作精准聚焦裁剪截图（保存在 screenshots/ppt_cropped/）。
去掉 GNOME 顶部黑条、左侧 Dock 栏、无用命令行空白，突出最核心的反汇编、GDB 内存、xxd 与执行输出区！
"""
import os
from PIL import Image, ImageChops

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
SRC = os.path.join(ROOT, "screenshots")
DST = os.path.join(ROOT, "screenshots", "ppt_cropped")
os.makedirs(DST, exist_ok=True)


def auto_trim_terminal(im, top_crop=70, left_crop=74, right_pad=16, bottom_crop=10, pad=14):
    """裁去 GNOME 外壳，并按文字像素紧凑包围盒裁掉底部与右侧大片空白。"""
    w, h = im.size
    work = im.crop((left_crop, top_crop, w - right_pad, h - bottom_crop))
    bg = work.getpixel((work.width - 8, work.height - 8))
    bg_im = Image.new("RGB", work.size, bg)
    diff = ImageChops.difference(work, bg_im)
    bbox = diff.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(work.width, r + pad)
        b = min(work.height, b + pad)
        return work.crop((l, t, r, b))
    return work


def main():
    # 先对全部 20 张原图做自动去边框去空白裁剪
    targets = [
        ("task1/02-hello-source.png", "t1_hello_source.png", None),
        ("task1/03-compile-link-run.png", "t1_compile_run.png", None),
        ("task1/04-objdump.png", "t1_objdump.png", None),
        ("task1/05-xxd.png", "t1_xxd.png", None),
        ("task1/06-shellcode-extract.png", "t1_extract_39b.png", None),
        ("task1/07-relocation.png", "t1_relocation.png", None),
        ("task2/2a-01-run-shell.png", "t2a_run_shell.png", None),
        ("task2/2a-02-objdump.png", "t2a_objdump.png", None),
        ("task2/2a-03-gdb-address.png", "t2a_gdb_rbx.png", None),
        ("task2/2a-04-gdb-argv.png", "t2a_gdb_argv.png", None),
        ("task2/2a-05-zeros-original.png", "t2a_zeros_orig.png", None),
        ("task2/2b-01-run-shell.png", "t2b_run_shell.png", None),
        ("task2/2b-02-zerocheck.png", "t2b_zerocheck.png", None),
        ("task2/2c-01-run.png", "t2c_run.png", None),
        ("task2/2c-02-zerocheck.png", "t2c_zerocheck.png", None),
        ("task2/2d-01-run.png", "t2d_run.png", None),
        ("task2/2d-02-zerocheck.png", "t2d_zerocheck.png", None),
        ("task3/3a-01-run.png", "t3a_run.png", None),
        ("task3/3a-02-zerocheck.png", "t3a_zerocheck.png", None),
    ]

    for rel, out_name, _ in targets:
        p = os.path.join(SRC, rel)
        im = Image.open(p).convert("RGB")
        # 特殊精细裁剪：只保留最有意义的指令/输出区，去掉多余空行与无关提示符
        if out_name == "t1_objdump.png":
            # 只保留 <_start>: 反汇编主体（去掉前面 file format 空白行和最后提示符）
            trimmed = auto_trim_terminal(im, top_crop=195, bottom_crop=230)
        elif out_name == "t1_relocation.png":
            # 保留 readelf -r 重定位记录到 objdump 401005 改写后地址核心区
            trimmed = auto_trim_terminal(im, top_crop=70, bottom_crop=110)
        elif out_name == "t2a_gdb_rbx.png":
            # 保留 Breakpoint 1 到 0x4000a8: "/bin/sh" 核心断点检查区（避免裁到首行字头）
            trimmed = auto_trim_terminal(im, top_crop=280, bottom_crop=60)
        elif out_name == "t2a_gdb_argv.png":
            # 只保留 x/3gx $rbx+8 核心内存打印区
            trimmed = auto_trim_terminal(im, top_crop=70, bottom_crop=40)
        elif out_name == "t2c_run.png":
            # 保留命令与 hello / ls 输出前几行核心文件体积对比（不用拖长串）
            trimmed = auto_trim_terminal(im, top_crop=70, bottom_crop=60)
        else:
            trimmed = auto_trim_terminal(im)

        out_p = os.path.join(DST, out_name)
        trimmed.save(out_p)
        print(f"{out_name:24s}: {im.size} -> {trimmed.size}")

    print("ALL PPT CROPPED SCREENSHOTS READY!")


if __name__ == "__main__":
    main()
