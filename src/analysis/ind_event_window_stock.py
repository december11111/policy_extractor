# -*- coding: utf-8 -*-
# @Description: 计算政策事件窗口的行业指数收益率（3天和5天）

import pandas as pd
import numpy as np
import os
import json


def load_industry_data(industry):
    """加载行业指数数据（从BigQuant导出的CSV）"""
    # 行业指数文件路径
    industry_files = {
        '汽车': r'D:\policy_extractor\data\analysis\sw_汽车.csv',
        '医药生物': r'D:\policy_extractor\data\analysis\sw_医药生物.csv',
        '计算机': r'D:\policy_extractor\data\analysis\sw_计算机.csv',
        '电气设备': r'D:\policy_extractor\data\analysis\sw_电气设备.csv',
    }

    filepath = industry_files.get(industry)
    if not filepath or not os.path.exists(filepath):
        print(f"⚠️ 找不到 {industry} 行业指数数据: {filepath}")
        return None

    df = pd.read_csv(filepath)
    df['trade_date'] = pd.to_datetime(df['date'])
    df = df.sort_values('trade_date')
    df['return_pct'] = df['pct_chg'] * 100  # 转为百分比
    return df


def calculate_signal_strength(direction, intensity, timeline):
    """计算信号强度"""
    direction_score = {"扶持": 1, "中性": 0, "限制": -1}
    intensity_score = {"强": 1.0, "中": 0.5, "弱": 0.2}
    timeline_score = {"短期": 1.0, "中期": 0.6, "长期": 0.3}

    w_dir = 0.6
    w_int = 0.3
    w_time = 0.1

    score = (direction_score.get(direction, 0) * w_dir +
             intensity_score.get(intensity, 0.5) * w_int +
             timeline_score.get(timeline, 0.6) * w_time)

    return round(score, 3)


def load_policy_data():
    """加载政策数据"""
    filepath = r'D:\policy_extractor\data\annotated\llm_labeled_converted.json'

    print(f"正在读取: {filepath}")

    if not os.path.exists(filepath):
        print(f"❌ 文件不存在: {filepath}")
        return pd.DataFrame()

    with open(filepath, 'r', encoding='utf-8') as f:
        policies = json.load(f)

    print(f"✅ 读取到 {len(policies)} 条政策")

    # 行业映射表
    industry_mapping = {
        "汽车": "汽车",
        "新能源汽车": "汽车",
        "电气设备": "电气设备",
        "新能源": "电气设备",
        "电力": "电气设备",
        "计算机": "计算机",
        "科技": "计算机",
        "人工智能": "计算机",
        "数字经济": "计算机",
        "医药生物": "医药生物",
        "医药": "医药生物",
        "医疗": "医药生物",
        "中医药": "医药生物",
        "非银金融": "非银金融",
        "金融": "非银金融",
        "保险": "非银金融",
        "证券": "非银金融",
        "商业贸易": "商业贸易",
        "外贸": "商业贸易",
    }

    records = []

    for p in policies:
        # 获取行业字段
        industry_raw = p.get('industries', '')

        # 如果 industries 是列表，取第一个
        if isinstance(industry_raw, list):
            industry_raw = industry_raw[0] if industry_raw else ''

        # 映射行业
        mapped_industry = industry_mapping.get(industry_raw, None)

        # 如果映射不到，尝试从标题中提取关键词
        if mapped_industry is None:
            title = p.get('title', '')
            if '汽车' in title or '新能源车' in title or '以旧换新' in title:
                mapped_industry = '汽车'
            elif '新能源' in title or '光伏' in title or '风电' in title or '电力' in title:
                mapped_industry = '电气设备'
            elif 'AI' in title or '人工智能' in title or '数据' in title or '数字化' in title:
                mapped_industry = '计算机'
            elif '医药' in title or '医疗' in title or '中医药' in title or '养老' in title:
                mapped_industry = '医药生物'
            elif '保险' in title or '金融' in title or '证券' in title:
                mapped_industry = '非银金融'
            elif '外贸' in title or '贸易' in title:
                mapped_industry = '商业贸易'
            else:
                continue  # 无法映射的跳过

        # 计算信号强度
        direction = p.get('direction', '中性')
        intensity = p.get('intensity', '中')
        timeline = p.get('timeline', '短期')
        signal = calculate_signal_strength(direction, intensity, timeline)

        # 解析日期
        date_str = p.get('date', '')
        try:
            if '年' in date_str:
                date_str = date_str.replace('年', '-').replace('月', '-').replace('日', '')
            event_date = pd.to_datetime(date_str)
        except:
            continue

        records.append({
            'title': p.get('title', '')[:50],
            'event_date': event_date,
            'industry': mapped_industry,
            'direction': direction,
            'intensity': intensity,
            'timeline': timeline,
            'signal_strength': signal
        })

    result_df = pd.DataFrame(records)
    print(f"✅ 有效政策: {len(result_df)} 条")
    print(f"\n行业分布:")
    print(result_df['industry'].value_counts())

    return result_df


def find_next_trading_days(df, event_date, days):
    """找到事件日之后第 N 个交易日的收益率"""
    future_dates = df[df['trade_date'] > event_date].copy()

    if len(future_dates) < days:
        return None, None

    target_row = future_dates.iloc[days - 1]
    target_return = target_row['return_pct']

    return target_row['trade_date'], target_return


def compute_event_returns(policy_df, windows=[3, 5]):
    """计算所有政策的事件窗口收益率（3天和5天）"""
    results = []

    for idx, policy in policy_df.iterrows():
        event_date = policy['event_date']
        industry = policy['industry']
        signal = policy['signal_strength']

        industry_df = load_industry_data(industry)
        if industry_df is None:
            continue

        # 找最近的交易日
        if event_date not in industry_df['trade_date'].values:
            next_dates = industry_df[industry_df['trade_date'] > event_date]
            if len(next_dates) == 0:
                continue
            event_date = next_dates.iloc[0]['trade_date']

        row = {
            'title': policy['title'],
            'event_date': event_date,
            'industry': industry,
            'signal_strength': signal,
            'direction': policy['direction'],
            'intensity': policy['intensity']
        }

        for w in windows:
            target_date, ret = find_next_trading_days(industry_df, event_date, w)
            if target_date is not None:
                row[f'return_{w}d'] = ret
            else:
                row[f'return_{w}d'] = np.nan

        results.append(row)

    return pd.DataFrame(results)


def main():
    print("=" * 50)
    print("计算事件窗口收益率（3天和5天）- 使用行业指数")
    print("=" * 50)

    # 1. 加载政策数据
    policy_df = load_policy_data()

    if len(policy_df) == 0:
        print("❌ 没有有效的政策数据")
        return

    # 2. 计算事件窗口收益率
    print("\n" + "-" * 50)
    print("计算中...")
    print("-" * 50)

    results_df = compute_event_returns(policy_df, windows=[3, 5])

    # 3. 查看结果
    print(f"\n✅ 成功计算 {len(results_df)} 条政策的事件窗口收益率")

    if len(results_df) > 0:
        print("\n前10条结果预览:")
        print(results_df[['title', 'industry', 'signal_strength', 'return_3d', 'return_5d']].head(10))

    # 4. 保存结果
    output_file = r'D:\policy_extractor\data\analysis\event_returns_industry_3_5.csv'
    results_df.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"\n✅ 已保存: {output_file}")


if __name__ == '__main__':
    main()