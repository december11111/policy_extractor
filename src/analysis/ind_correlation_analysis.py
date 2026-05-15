# -*- coding: utf-8 -*-
# @Description: 政策信号与行业指数收益率的相关性分析（按行业分组）

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import os

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
matplotlib.rcParams['axes.unicode_minus'] = False


def load_data():
    """加载事件窗口收益率数据（行业指数版本）"""
    filepath = r'D:\policy_extractor\data\analysis\event_returns_industry_3_5.csv'

    if not os.path.exists(filepath):
        print(f"❌ 找不到文件: {filepath}")
        return None

    df = pd.read_csv(filepath)
    print(f"📋 加载 {len(df)} 条政策数据（行业指数）")
    return df


def calculate_industry_correlations(df):
    """按行业分组计算相关性（3天和5天）"""

    industries = df['industry'].unique()
    windows = ['return_3d', 'return_5d']
    window_names = ['3个交易日', '5个交易日']

    results = []

    for industry in industries:
        industry_df = df[df['industry'] == industry]

        for window, w_name in zip(windows, window_names):
            valid_data = industry_df[['signal_strength', window]].dropna()

            if len(valid_data) < 3:
                continue

            corr = valid_data['signal_strength'].corr(valid_data[window])

            results.append({
                '行业': industry,
                '窗口': w_name,
                '样本数': len(valid_data),
                '相关系数': round(corr, 4)
            })

    return pd.DataFrame(results)


def plot_industry_correlation(df):
    """绘制各行业的相关性柱状图（3天和5天并排）"""

    industries = df['industry'].unique()

    # 计算各行业3日和5日相关系数
    data_3d = []
    data_5d = []

    for industry in industries:
        industry_df = df[df['industry'] == industry]

        # 3日相关性
        valid_3d = industry_df[['signal_strength', 'return_3d']].dropna()
        corr_3d = valid_3d['signal_strength'].corr(valid_3d['return_3d']) if len(valid_3d) >= 3 else 0

        # 5日相关性
        valid_5d = industry_df[['signal_strength', 'return_5d']].dropna()
        corr_5d = valid_5d['signal_strength'].corr(valid_5d['return_5d']) if len(valid_5d) >= 3 else 0

        data_3d.append(corr_3d)
        data_5d.append(corr_5d)

    # 绘制并排柱状图
    fig, ax = plt.subplots(figsize=(10, 6))

    x = np.arange(len(industries))
    width = 0.35

    bars1 = ax.bar(x - width / 2, data_3d, width, label='3个交易日', color='steelblue')
    bars2 = ax.bar(x + width / 2, data_5d, width, label='5个交易日', color='coral')

    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax.set_xlabel('行业', fontsize=11)
    ax.set_ylabel('相关系数', fontsize=11)
    ax.set_title('各行业政策信号强度与行业指数收益率的相关性', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(industries)
    ax.legend()

    # 添加数值标签
    for bar in bars1:
        height = bar.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3 if height > 0 else -15),
                    textcoords="offset points",
                    ha='center', va='bottom' if height > 0 else 'top',
                    fontsize=9)

    for bar in bars2:
        height = bar.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3 if height > 0 else -15),
                    textcoords="offset points",
                    ha='center', va='bottom' if height > 0 else 'top',
                    fontsize=9)

    plt.tight_layout()

    output_file = r'D:\policy_extractor\data\analysis\industry_correlation_chart.png'
    plt.savefig(output_file, dpi=150)
    print(f"✅ 行业相关性图已保存: {output_file}")
    plt.show()


def main():
    print("=" * 50)
    print("政策信号与行业指数收益率相关性分析（按行业分组）")
    print("=" * 50)

    # 1. 加载数据
    df = load_data()
    if df is None:
        return

    # 2. 按行业分组的相关性
    print("\n" + "=" * 40)
    print("按行业分组的相关性分析")
    print("=" * 40)

    industry_corr = calculate_industry_correlations(df)
    print(industry_corr.to_string(index=False))

    # 3. 保存结果
    output_file = r'D:\policy_extractor\data\analysis\correlation_results_industry.csv'
    industry_corr.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"\n✅ 相关性结果已保存: {output_file}")

    # 4. 绘制柱状图
    print("\n" + "=" * 40)
    print("绘制行业相关性柱状图")
    print("=" * 40)
    plot_industry_correlation(df)


if __name__ == '__main__':
    main()