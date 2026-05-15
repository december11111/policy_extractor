# -*- coding: utf-8 -*-
# @Description: 准备相关性分析数据（输出带日期的分析数据）

import json
import pandas as pd
import os


def calculate_signal_strength(direction, intensity, timeline):
    """计算信号强度（加权求和）"""
    direction_score = {"扶持": 1, "中性": 0, "限制": -1}
    intensity_score = {"强": 1.0, "中": 0.5, "弱": 0.2}
    timeline_score = {"短期": 1.0, "中期": 0.6, "长期": 0.3}

    # 权重设置（可根据需求调整）
    w_dir = 0.6  # 方向权重
    w_int = 0.3  # 强度权重
    w_time = 0.1  # 时间权重

    score = (direction_score.get(direction, 0) * w_dir +
             intensity_score.get(intensity, 0.5) * w_int +
             timeline_score.get(timeline, 0.6) * w_time)

    return round(score, 3)


def main():
    print("=" * 60)
    print("准备相关性分析数据")
    print("=" * 60)

    # 读取标注数据
    input_file = r'D:\policy_extractor\data\annotated\llm_labeled_converted.json'

    if not os.path.exists(input_file):
        print(f"❌ 找不到文件: {input_file}")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        policies = json.load(f)

    print(f"📋 总政策数: {len(policies)}")

    # 打印第一条数据的字段，用于调试
    if policies:
        print(f"\n📌 字段列表: {list(policies[0].keys())}")

    # 准备相关性分析数据
    correlation_data = []

    for p in policies:
        # 必须有日期才能做相关性分析
        if not p.get('date'):
            continue

        # 修正：使用 industries 字段（映射后的申万行业）
        industry = p.get('industries', '综合')

        # 如果 industries 为空，尝试使用 original_industry
        if not industry or industry == '综合':
            industry = p.get('original_industry', '综合')

        signal = calculate_signal_strength(
            p.get('direction', '中性'),
            p.get('intensity', '中'),
            p.get('timeline', '短期')
        )

        correlation_data.append({
            'title': p['title'],
            'date': p['date'],
            'industry': industry,  # 申万一级行业
            'original_industry': p.get('original_industry', ''),  # 原始行业标签
            'direction': p.get('direction', '中性'),
            'intensity': p.get('intensity', '中'),
            'timeline': p.get('timeline', '短期'),
            'signal_strength': signal
        })

    print(f"\n✅ 可用于相关性分析: {len(correlation_data)} 条")

    # 按行业统计
    if correlation_data:
        df = pd.DataFrame(correlation_data)
        print("\n📊 按行业统计:")
        for industry, count in df['industry'].value_counts().items():
            print(f"   {industry}: {count} 条")

        print("\n📊 按方向统计:")
        for direction, count in df['direction'].value_counts().items():
            print(f"   {direction}: {count} 条")

        print("\n📊 信号强度分布:")
        print(f"   最小值: {df['signal_strength'].min():.3f}")
        print(f"   最大值: {df['signal_strength'].max():.3f}")
        print(f"   平均值: {df['signal_strength'].mean():.3f}")

        # 保存
        output_file = r'D:\policy_extractor\data\analysis\correlation_ready.csv'
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        df.to_csv(output_file, index=False, encoding='utf-8-sig')

        print(f"\n✅ 已保存: {output_file}")
        print("\n📌 该文件包含字段: title, date, industry, signal_strength, direction, intensity, timeline")
    else:
        print("❌ 没有有效数据")


if __name__ == '__main__':
    main()