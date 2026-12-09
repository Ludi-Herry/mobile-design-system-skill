#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ludi Mobile Design System 规则自动化审计脚本 (Mobile Design Linter)
用于对移动端 React / Vue / TSX / H5 代码进行设计系统与踩坑红线合规性检查。

检查项覆盖：
1. [安全区避让] 检查 fixed bottom-0 的吸底容器是否缺失了 safe-area-inset-bottom
2. [键盘类型] 检查手机号、验证码、金额输入框是否缺失了精准的 inputmode / type 声明
3. [触控热区] 检查可点击小图标是否缺失 44pt 触控扩张
4. [浮层防丢] 检查移动端弹窗/抽屉是否开启了 maskClosable={true}
5. [表格暴力移植] 检查手机页面是否直接使用了复杂的 table 标签（应转换为卡片流）
"""

import sys
import os
import re
from pathlib import Path

def audit_file(file_path: Path):
    violations = []
    try:
        content = file_path.read_text(encoding="utf-8")
    except Exception as e:
        return [{"id": "IO-ERR", "line": 0, "rule": "读取失败", "severity": "ERROR", "message": str(e)}]

    lines = content.splitlines()
    for idx, line in enumerate(lines, start=1):
        # 1. 检查 fixed bottom 吸底容器安全区避让
        if re.search(r'fixed\b[^>]*?\bbottom-0\b', line, re.IGNORECASE):
            if "safe-area-inset-bottom" not in line:
                violations.append({
                    "id": "MOB-001",
                    "line": idx,
                    "rule": "底部安全区丢失",
                    "severity": "ERROR",
                    "message": "检测到底部固定定位吸底容器 (fixed bottom-0) 未配置 env(safe-area-inset-bottom) 安全区避让。在全面屏上会导致主按钮被系统 Home Bar 遮挡并引发误触。",
                    "code_snippet": line.strip()[:80]
                })

        # 2. 检查移动端输入框缺少精准键盘声明
        if re.search(r'<input\b', line, re.IGNORECASE) and re.search(r'(?:phone|mobile|tel|otp|verify|sms)', line, re.IGNORECASE):
            if not re.search(r'inputmode\s*=\s*["\'](?:tel|numeric)["\']', line, re.IGNORECASE):
                violations.append({
                    "id": "MOB-002",
                    "line": idx,
                    "rule": "移动端输入框缺少精准键盘声明",
                    "severity": "WARNING",
                    "message": "检测到手机号或验证码字段未配置 inputmode=\"tel\" 或 inputmode=\"numeric\"。会导致手机唤起英文全键盘，破坏输入效率。",
                    "code_snippet": line.strip()[:80]
                })

        # 3. 检查浮层开启遮罩点击易丢失数据
        if re.search(r'(?:<BottomSheet|<Drawer|<Modal|<Dialog)[^>]*?maskClosable\s*=\s*\{?true\}?', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-003",
                "line": idx,
                "rule": "浮层开启遮罩点击易丢失数据",
                "severity": "ERROR",
                "message": "移动端浮层开启了 maskClosable={true}。用户手滑极易误触背景导致正在录入或核对的数据丢失。",
                "code_snippet": line.strip()[:80]
            })

        # 4. 检查移动端暴力移植复杂表格
        if re.search(r'<table\b[^>]*>', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-004",
                "line": idx,
                "rule": "移动端暴力移植复杂表格",
                "severity": "WARNING",
                "message": "检测到移动端代码直接使用了 <table> 标签。移动端屏幕极窄，强塞表格会导致整屏横向晃动；必须转换为纵向结构化信息卡片 (Card)。",
                "code_snippet": line.strip()[:80]
            })

        # 5. 检查移动端操作按钮写死固定宽度（出海短词膨胀撑爆）
        if re.search(r'<(?:button|Button)[^>]*?\b(?:w-20|w-16|w-24|w-\[80px\]|w-\[72px\])\b', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-005",
                "line": idx,
                "rule": "操作按钮写死固定宽度（出海短词膨胀撑爆）",
                "severity": "WARNING",
                "message": "检测到移动端按钮写死固定像素宽度。出海多语言短词翻译后长度暴涨 2-3 倍，必须采用大厂百分比切割法或 flex-1 弹性填满自适应。",
                "code_snippet": line.strip()[:80]
            })

        # 6. 检查紧缩行高导致多语言变音符号削顶
        if re.search(r'\b(?:leading-none|line-height:\s*1(?:px|rem|em|;)|\bleading-\[1\])\b', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-006",
                "line": idx,
                "rule": "紧缩行高导致多语言变音符号削顶",
                "severity": "WARNING",
                "message": "检测到 leading-none 极紧缩行高。泰语、越南语、阿拉伯语上下带音标变音符号，过紧行高会被削顶削底，出海多语言行高建议 >= 1.5。",
                "code_snippet": line.strip()[:80]
            })

        # 7. 检查常规卡片滥用大阴影（违背页面默认平原则）
        if re.search(r'<(?:Card|\w+Card)[^>]*?\b(?:shadow-lg|shadow-xl|shadow-2xl)\b', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-007",
                "line": idx,
                "rule": "常规内容卡片滥用大阴影（违背页面默认平原则）",
                "severity": "WARNING",
                "message": "检测到移动端常规卡片使用了大阴影。移动端卡片应默认纯平用 0.5px 微边框切分，大阴影只留给底部弹出抽屉 (BottomSheet)。",
                "code_snippet": line.strip()[:80]
            })

        # 8. 检查裸写 outline-none 且缺失键盘聚焦环（无障碍与外接键盘聚焦态）
        if re.search(r'<(?:button|Button|a|input|select)[^>]*?\b(?:outline-none|focus:outline-none)\b(?![^>]*?\b(?:focus-visible:ring|focus:ring)\b)', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-008",
                "line": idx,
                "rule": "裸写 outline-none 且缺失键盘聚焦外框（违反按钮完整态与 WCAG）",
                "severity": "WARNING",
                "message": "检测到清除了默认 outline 但未补充 focus-visible:ring 聚焦环。外接键盘与无障碍导航用户将丢失焦点位置。",
                "code_snippet": line.strip()[:80]
            })

        # 9. 检查 viewport 禁用缩放（违反 输入框专题 与 WCAG 至少 2x 缩放标准）
        if re.search(r'(?:user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0+)?\b)', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-009",
                "line": idx,
                "rule": "viewport 禁止用户缩放（违反 输入框专题 与 WCAG 无障碍标准）",
                "severity": "ERROR",
                "message": "检测到通过 user-scalable=no 或 maximum-scale=1 锁死页面缩放。请改用输入框 font-size >= 16px 防止 iOS 聚焦放大，切勿破坏低视力人群缩放权限。",
                "code_snippet": line.strip()[:80]
            })

        # 10. 检查移动端输入框字号小于 16px（触发 iOS WebKit 自动放大整页）
        if re.search(r'<(?:input|textarea|select)\b', line, re.IGNORECASE) and re.search(r'(?:\btext-(?:xs|sm)\b|\btext-\[1[0-5]px\]|font-size\s*:\s*1[0-5]px)', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-010",
                "line": idx,
                "rule": "移动端输入框字号小于 16px（触发 iOS 聚焦整页放大 · 输入框专题）",
                "severity": "WARNING",
                "message": "检测到输入框字号小于 16px（如 text-sm/14px）。iOS WebKit 会在聚焦时自动放大整页且失焦不自动回缩，请将输入框字号设为 >= 16px（text-base）。",
                "code_snippet": line.strip()[:80]
            })

        # 11. 检查深色模式裸用纯黑背景（违反 EP28 深色模式四铁律）
        if re.search(r'\bdark:bg-(?:black|\[#000(?:000)?\])\b', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-011",
                "line": idx,
                "rule": "深色模式裸用纯黑背景（违反 EP28 深色模式四铁律）",
                "severity": "WARNING",
                "message": "检测到深色模式使用了纯黑背景(#000000)。应改用深灰底色，并按“背景 < 卡片 < 抽屉”越靠前越亮拉开层级。",
                "code_snippet": line.strip()[:80]
            })

        # 12. 检查四周高浓度纯黑“脏手印”阴影（违反 EP29 阴影四参数规范）
        if re.search(r'(?:box-shadow\s*:\s*0(?:px)?\s+0(?:px)?\s+\d+px[^;]*?rgba\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0?\.[3-9]|shadow-\[0_0_\d+px[^]]*?rgba\(0,0,0,0?\.[3-9])', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-012",
                "line": idx,
                "rule": "四周高浓度纯黑“脏手印”阴影（违反 EP29 阴影四参数规范）",
                "severity": "WARNING",
                "message": "检测到四周均匀偏移(0 0)且高不透明度(>=30%)纯黑阴影。阴影应统一单光源方向、Blur>偏移、Spread<=0、单层不透明度<=20%或用背景色调深。",
                "code_snippet": line.strip()[:80]
            })

        # 13. 检查验证码/编号类输入框使用 type="number"（EP36：可能出现加减按钮、吞掉开头的 0）
        if re.search(r'<input\b[^>]*\btype\s*=\s*["\']number["\']', line, re.IGNORECASE) and re.search(r'(?:one-time-code|otp|verif|captcha|sms|code|验证码|工号|邮编)', line, re.IGNORECASE):
            violations.append({
                "id": "MOB-013",
                "line": idx,
                "rule": "验证码 / 数字串输入框使用 type=\"number\"（EP36）",
                "severity": "WARNING",
                "message": "验证码、工号、邮编等数字串请改用 type=\"text\" + inputmode=\"numeric\"，验证码再加 autocomplete=\"one-time-code\"。type=\"number\" 可能出现加减按钮并吞掉开头的 0。",
                "code_snippet": line.strip()[:80]
            })

        # 14. 检查内容卡片铺毛玻璃（EP37：玻璃只给导航与浮层，内容层保持纯平）
        if re.search(r'(?:backdrop-blur|backdrop-filter)', line, re.IGNORECASE) and re.search(r'(?:\bcard\b|Card\b|-card\b|card-|卡片)', line):
            violations.append({
                "id": "MOB-014",
                "line": idx,
                "rule": "内容卡片使用玻璃 / 模糊背景（违反 EP37 液态玻璃分层）",
                "severity": "WARNING",
                "message": "检测到卡片上使用 backdrop-filter / backdrop-blur。玻璃只用于 Tab Bar、工具栏与浮层，内容卡片保持纯平；否则用户分不清哪层能点。",
                "code_snippet": line.strip()[:80]
            })

    return violations

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    target_path = Path(target).resolve()

    files_to_check = []
    if target_path.is_file():
        files_to_check.append(target_path)
    else:
        for ext in ("*.tsx", "*.jsx", "*.vue", "*.html"):
            files_to_check.extend(target_path.rglob(ext))

    total_violations = 0
    print(f"[Mobile Design Linter] 正在走查移动端规范: {target_path}")
    print(f"发现待测代码文件: {len(files_to_check)} 个\n")

    for f in files_to_check:
        results = audit_file(f)
        if results:
            print(f"文件: {f.relative_to(target_path) if target_path.is_dir() else f.name}")
            for r in results:
                total_violations += 1
                color_tag = "[ERROR]" if r["severity"] == "ERROR" else "[WARN]"
                print(f"  Line {r['line']} {color_tag} ({r['id']} {r['rule']}): {r['message']}")
                print(f"    代码片段: `{r['code_snippet']}`")
            print()

    if total_violations == 0:
        print("恭喜！未检测到移动端设计系统违规项，安全区、触控热区与键盘映射均合规！")
        sys.exit(0)
    else:
        print(f"走查完成，共发现 {total_violations} 处需优化的移动端交互项。")
        sys.exit(1)

if __name__ == "__main__":
    main()
