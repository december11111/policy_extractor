# -*- coding: utf-8 -*-
# @Description: 导入标注结果（保留完整正文和日期）

import json
import pandas as pd
import os


def main():
    excel_file = r'D:\policy_extractor\data\annotated\industry_label_template.xlsx'

    if not os.path.exists(excel_file):
        print(f"❌ 找不到文件: {excel_file}")
        return

    # 读取原始抓取的政策（包含完整正文和日期）
    raw_file = r'D:\policy_extractor\data\raw\industry_policies.json'
    if not os.path.exists(raw_file):
        print(f"❌ 找不到原始数据: {raw_file}")
        print("请先运行 batch_crawl_by_industry.py")
        return

    with open(raw_file, 'r', encoding='utf-8') as f:
        raw_policies = {p['title']: p for p in json.load(f)}

    df = pd.read_excel(excel_file)

    policies = []
    missing_date = []
    missing_content = []

    for _, row in df.iterrows():
        title = row['标题']

        # 从原始数据中获取完整正文和日期
        raw = raw_policies.get(title, {})
        full_content = raw.get('content', '')
        raw_date = raw.get('date', '')

        # 如果找不到完整正文，则用预览
        if not full_content:
            full_content = row['正文预览']
            missing_content.append(title)

        # 日期优先使用原始抓取的，否则用Excel中的
        date = raw_date if raw_date else row.get('发布日期', '')
        if not date:
            missing_date.append(title)

        # 获取人工标注值
        direction = row['政策方向(人工)'] if pd.notna(row['政策方向(人工)']) and row['政策方向(人工)'] else row[
            '政策方向(自动)']
        intensity = row['政策力度(人工)'] if pd.notna(row['政策力度(人工)']) and row['政策力度(人工)'] else row[
            '政策力度(自动)']
        timeline = row['实施时间(人工)'] if pd.notna(row['实施时间(人工)']) and row['实施时间(人工)'] else row[
            '实施时间(自动)']

        policies.append({
            'title': title,
            'date': date,
            'content': full_content,
            'content_length': len(full_content),
            'industry': row['行业'],
            'direction': direction,
            'industries': row['涉及行业(申万)'],
            'intensity': intensity,
            'timeline': timeline,
            'source': '国务院'
        })

    # 保存
    output_file = r'D:\policy_extractor\data\annotated\industry_labeled.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(policies, f, ensure_ascii=False, indent=2)

    print(f"✅ 导入完成: {len(policies)} 条政策")

    # 检查质量
    full_content_count = sum(1 for p in policies if p['content_length'] > 500)
    has_date_count = sum(1 for p in policies if p.get('date'))

    print(f"\n📊 数据质量:")
    print(f"   完整正文 (>500字): {full_content_count} 条")
    print(f"   有日期: {has_date_count} 条")

    if missing_content:
        print(f"\n⚠️ 正文过短 ({len(missing_content)} 条):")
        for t in missing_content[:3]:
            print(f"   - {t[:50]}")

    if missing_date:
        print(f"\n⚠️ 缺少日期 ({len(missing_date)} 条):")
        for t in missing_date[:5]:
            print(f"   - {t[:50]}")

    # 方向分布
    direction_count = {'扶持': 0, '限制': 0, '中性': 0}
    for p in policies:
        direction_count[p['direction']] += 1
    print(
        f"\n📈 方向分布: 扶持={direction_count['扶持']}, 限制={direction_count['限制']}, 中性={direction_count['中性']}")


if __name__ == '__main__':
    main()