# -*- coding: utf-8 -*-
# @Description: 统计政策数据分布（方向、力度、时间）

import json


def main():
    # 读取数据
    input_file = r'D:\policy_extractor\data\annotated\llm_labeled_converted.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        policies = json.load(f)

    total = len(policies)

    # 初始化计数器
    direction_count = {'扶持': 0, '限制': 0, '中性': 0}
    intensity_count = {'强': 0, '中': 0, '弱': 0}
    timeline_count = {'短期': 0, '中期': 0, '长期': 0}

    for p in policies:
        direction = p.get('direction', '中性')
        intensity = p.get('intensity', '中')
        timeline = p.get('timeline', '短期')

        direction_count[direction] = direction_count.get(direction, 0) + 1
        intensity_count[intensity] = intensity_count.get(intensity, 0) + 1
        timeline_count[timeline] = timeline_count.get(timeline, 0) + 1

    # 打印统计结果
    print("=" * 50)
    print("训练数据分布统计")
    print("=" * 50)
    print(f"总数据量: {total} 条\n")

    print("政策方向分布:")
    for direction in ['扶持', '限制', '中性']:
        count = direction_count[direction]
        pct = count / total * 100 if total > 0 else 0
        print(f"  {direction}: {count}条 ({pct:.0f}%)")

    print("\n政策力度分布:")
    for intensity in ['强', '中', '弱']:
        count = intensity_count[intensity]
        pct = count / total * 100 if total > 0 else 0
        print(f"  {intensity}: {count}条 ({pct:.0f}%)")

    print("\n实施时间分布:")
    for timeline in ['短期', '中期', '长期']:
        count = timeline_count[timeline]
        pct = count / total * 100 if total > 0 else 0
        print(f"  {timeline}: {count}条 ({pct:.0f}%)")

    # 生成表格格式（可直接粘贴到论文）
    print("\n" + "=" * 50)
    print("表格格式（可直接复制到论文）:")
    print("=" * 50)
    print("| 字段 | 类别 | 数量 | 占比 |")
    print("|------|------|------|------|")
    for direction in ['扶持', '限制', '中性']:
        count = direction_count[direction]
        pct = count / total * 100 if total > 0 else 0
        print(f"| 政策方向 | {direction} | {count}条 | {pct:.0f}% |")
    for intensity in ['强', '中', '弱']:
        count = intensity_count[intensity]
        pct = count / total * 100 if total > 0 else 0
        print(f"| 政策力度 | {intensity} | {count}条 | {pct:.0f}% |")
    for timeline in ['短期', '中期', '长期']:
        count = timeline_count[timeline]
        pct = count / total * 100 if total > 0 else 0
        print(f"| 实施时间 | {timeline} | {count}条 | {pct:.0f}% |")


if __name__ == '__main__':
    main()