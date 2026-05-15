# -*- coding: utf-8 -*-
# @Description: 生成按行业分类的标注Excel

import json
import pandas as pd
import os

# 申万行业映射（用于规则版自动标注）
INDUSTRY_MAPPING = {
    "汽车": "汽车",
    "电气设备": "电气设备",
    "计算机": "计算机",
    "医药生物": "医药生物",
}

# 方向关键词
DIRECTION_SUPPORT_KEYWORDS = ["支持", "鼓励", "促进", "补贴", "优惠", "减免", "奖励", "推动", "培育"]
DIRECTION_RESTRICT_KEYWORDS = ["禁止", "不得", "处罚", "罚款", "限制", "严禁", "整治"]

# 力度判断
INTENSITY_STRONG = ["国务院令", "国务院", "中共中央", "中办", "国办", "多部门"]
INTENSITY_MEDIUM = ["通知", "意见", "办法", "规定", "方案", "批复"]


def auto_label_direction(text):
    text_lower = text.lower()
    for kw in DIRECTION_SUPPORT_KEYWORDS:
        if kw in text_lower:
            return "扶持"
    for kw in DIRECTION_RESTRICT_KEYWORDS:
        if kw in text_lower:
            return "限制"
    return "中性"


def auto_label_intensity(text):
    text_lower = text.lower()
    for kw in INTENSITY_STRONG:
        if kw in text_lower:
            return "强"
    for kw in INTENSITY_MEDIUM:
        if kw in text_lower:
            return "中"
    return "中"


def auto_label_timeline(text):
    text_lower = text.lower()
    if "即日起" in text_lower or "自发布之日起" in text_lower:
        return "短期"
    if "十五五" in text_lower or "十四五" in text_lower or "2030" in text_lower:
        return "长期"
    return "短期"


def main():
    input_file = r'D:\policy_extractor\data\raw\industry_policies.json'

    if not os.path.exists(input_file):
        print(f"❌ 找不到文件: {input_file}")
        print("请先运行 batch_crawl_by_industry.py")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        policies = json.load(f)

    print(f"📋 共 {len(policies)} 条政策")

    # 准备标注数据
    label_data = []
    for i, p in enumerate(policies, 1):
        title = p.get('title', '')
        content = p.get('content', '')
        text = title + ' ' + content
        industry = p.get('industry', '')

        # 规则版自动标注（辅助人工）
        auto_direction = auto_label_direction(text)
        auto_intensity = auto_label_intensity(text)
        auto_timeline = auto_label_timeline(text)

        label_data.append({
            'ID': i,
            '行业': industry,
            '标题': title,
            '发布日期': p.get('date', ''),
            '正文预览': content[:500],
            '政策方向': auto_direction,
            '涉及行业(申万)': INDUSTRY_MAPPING.get(industry, industry),
            '政策力度': auto_intensity,
            '实施时间': auto_timeline,
            '备注': ''
        })

    # 保存Excel
    output_file = r'D:\policy_extractor\data\annotated\industry_label_template.xlsx'
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    df = pd.DataFrame(label_data)
    df.to_excel(output_file, index=False, engine='openpyxl')

    print(f"\n✅ 标注模板已创建: {output_file}")

if __name__ == '__main__':
    main()