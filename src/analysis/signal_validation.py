# -*- coding: utf-8 -*-
# @Description: 投资信号量化与效果验证
import json

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

from src.analysis.industry_mapping import IndustryMapper


class SignalValidator:
    """政策信号验证器"""

    def __init__(self, policies, mapper):
        """
        policies: 标注好的政策列表
        mapper: IndustryMapper 实例
        """
        self.policies = policies
        self.mapper = mapper

    def generate_signal_matrix(self):
        """生成行业-政策信号矩阵"""
        matrix = []
        for policy in self.policies:
            text = policy.get('title', '') + ' ' + policy.get('content', '')
            industries = self.mapper.map_policy_to_industries(text)

            for industry in industries:
                matrix.append({
                    '行业': industry,
                    '政策标题': policy.get('title', ''),
                    '政策方向': policy.get('direction', ''),
                    '政策力度': policy.get('intensity', ''),
                    '实施时间': policy.get('timeline', ''),
                    '发布时间': policy.get('date', ''),
                    '信号强度': self.mapper.calculate_signal_strength(policy)
                })
        return pd.DataFrame(matrix)

    def calculate_signal_stats(self):
        """计算信号强度统计"""
        matrix = self.generate_signal_matrix()

        stats = {
            '总政策数': len(self.policies),
            '总信号数': len(matrix),
            '平均信号强度': matrix['信号强度'].mean(),
            '扶持类信号数': len(matrix[matrix['政策方向'] == '扶持']),
            '限制类信号数': len(matrix[matrix['政策方向'] == '限制']),
            '中性类信号数': len(matrix[matrix['政策方向'] == '中性']),
            '行业分布': matrix['行业'].value_counts().to_dict()
        }
        return stats

    def plot_signal_timeline(self, industry=None):
        """绘制信号强度时间线"""
        matrix = self.generate_signal_matrix()

        if industry:
            matrix = matrix[matrix['行业'] == industry]

        if matrix.empty:
            print("无数据")
            return

        # 按时间排序
        matrix['发布时间'] = pd.to_datetime(matrix['发布时间'], errors='coerce')
        matrix = matrix.sort_values('发布时间')

        fig, ax = plt.subplots(figsize=(12, 5))

        colors = {'扶持': 'green', '限制': 'red', '中性': 'gray'}
        for direction, color in colors.items():
            subset = matrix[matrix['政策方向'] == direction]
            ax.scatter(subset['发布时间'], subset['信号强度'],
                       c=color, label=direction, s=50, alpha=0.7)

        ax.set_xlabel('发布时间')
        ax.set_ylabel('信号强度')
        ax.set_title(f'政策信号强度时间线{" - " + industry if industry else ""}')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('signal_timeline.png', dpi=150)
        plt.show()
        return fig

    def correlation_analysis(self):
        """
        相关性分析（简化版）
        注意：需要 Tushare 获取真实行业指数数据
        """
        print("=" * 50)
        print("信号强度分析报告")
        print("=" * 50)

        stats = self.calculate_signal_stats()

        print(f"\n📊 基本统计:")
        print(f"   总政策数: {stats['总政策数']}")
        print(f"   总信号数: {stats['总信号数']}")
        print(f"   平均信号强度: {stats['平均信号强度']:.3f}")
        print(f"   扶持类信号: {stats['扶持类信号数']}")
        print(f"   限制类信号: {stats['限制类信号数']}")
        print(f"   中性类信号: {stats['中性类信号数']}")

        print(f"\n🏭 行业分布 (Top 5):")
        sorted_industries = sorted(stats['行业分布'].items(), key=lambda x: x[1], reverse=True)[:5]
        for industry, count in sorted_industries:
            print(f"   {industry}: {count} 条信号")

        return stats

    def simulate_market_impact(self):
        """
        模拟市场影响分析
        由于无法获取实时指数数据，这里用模拟数据演示分析框架
        """
        print("\n" + "=" * 50)
        print("事件窗口分析（模拟数据演示）")
        print("=" * 50)

        matrix = self.generate_signal_matrix()

        # 按政策方向分组统计
        results = {}
        for direction in ['扶持', '限制', '中性']:
            subset = matrix[matrix['政策方向'] == direction]
            if len(subset) > 0:
                results[direction] = {
                    '信号数量': len(subset),
                    '平均强度': subset['信号强度'].mean(),
                    '行业覆盖': subset['行业'].nunique()
                }

        print("\n按政策方向分组:")
        for direction, data in results.items():
            print(f"\n   {direction}类政策:")
            print(f"      信号数量: {data['信号数量']}")
            print(f"      平均强度: {data['平均强度']:.3f}")
            print(f"      覆盖行业: {data['行业覆盖']}个")

        print("\n" + "=" * 50)
        print("注: 以上为信号强度分析")
        print("实际市场影响分析需结合 Tushare 获取的行业指数数据")
        print("=" * 50)

        return results


# 使用示例
if __name__ == '__main__':
    # 加载标注数据
    with open('../../data/annotated/all_30_labeled.json', 'r', encoding='utf-8') as f:
        policies = json.load(f)

    mapper = IndustryMapper()
    validator = SignalValidator(policies, mapper)

    # 1. 生成信号矩阵
    matrix = validator.generate_signal_matrix()
    print(f"生成信号矩阵: {len(matrix)} 条记录")
    print(matrix.head(10))

    # 2. 统计分析
    stats = validator.correlation_analysis()

    # 3. 绘制时间线
    validator.plot_signal_timeline()