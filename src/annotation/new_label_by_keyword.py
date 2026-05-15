# -*- coding: utf-8 -*-
# @Description: 重新编号并映射申万一级行业

import json

# 申万一级行业映射（非标准名称转标准）
INDUSTRY_MAPPING = {
    # === 标准名称（直接保留）===
    "汽车": "汽车",
    "电气设备": "电气设备",
    "计算机": "计算机",
    "医药生物": "医药生物",
    "非银金融": "非银金融",
    "商业贸易": "商业贸易",
    "机械设备": "机械设备",
    "农林牧渔": "农林牧渔",
    "交通运输": "交通运输",
    "公用事业": "公用事业",
    "银行": "银行",
    "传媒": "传媒",
    "电子": "电子",
    "通信": "通信",
    "房地产": "房地产",
    "建筑装饰": "建筑装饰",
    "采掘": "采掘",
    "化工": "化工",
    "钢铁": "钢铁",
    "有色金属": "有色金属",
    "建筑材料": "建筑材料",
    "家用电器": "家用电器",
    "纺织服装": "纺织服装",
    "食品饮料": "食品饮料",
    "休闲服务": "休闲服务",
    "国防军工": "国防军工",
    "轻工制造": "轻工制造",
    "综合": "综合",

    # === 汽车相关 ===
    "新能源汽车": "汽车",
    "充电设施": "汽车",
    "电池": "汽车",
    "电动汽车充电设施": "汽车",
    "汽车,电池": "汽车",
    "汽车流通消费": "汽车",
    "智能网联汽车": "汽车",
    "燃料电池汽车": "汽车",
    "电池,新能源汽车,锂电材料": "汽车",
    "新能源汽车,动力电池": "汽车",
    "新能源汽车,动力电池,储能技术": "汽车",
    "动力电池": "汽车",

    # === 电气设备/新能源相关 ===
    "新能源": "电气设备",
    "电力,新能源,售电": "电气设备",
    "新能源,电力,能源": "电气设备",
    "海上风电": "电气设备",
    "海上风电,海上油气开发": "电气设备",
    "风电装备": "电气设备",
    "新能源,储能": "电气设备",
    "锂电池,储能": "电气设备",
    "氢能,储能": "电气设备",
    "储能": "电气设备",
    "新型储能": "电气设备",
    "储能,智能电网": "电气设备",
    "新能源发电": "电气设备",
    "煤炭,新能源": "电气设备",
    "油气勘探开发,新能源": "电气设备",
    "电池小镇": "电气设备",
    "风电,光伏,新能源": "电气设备",
    "电力": "电气设备",
    "电网": "电气设备",
    "新能源消纳": "电气设备",

    # === 计算机/数字/科技相关 ===
    "科技": "计算机",
    "人工智能": "计算机",
    "科技,教育": "计算机",
    "招标投标": "计算机",
    "制造业": "计算机",
    "能源": "计算机",
    "数字消费": "计算机",
    "质量认证": "计算机",
    "电子商务,数字消费": "计算机",
    "中小企业": "计算机",
    "教育": "计算机",
    "养老服务": "计算机",
    "数字化绿色化协同转型发展": "计算机",
    "软件和信息技术服务业": "计算机",
    "大数据产业": "计算机",
    "集成电路,软件": "计算机",
    "电信服务,互联网,终端设备,智慧健康养老,老年用品": "计算机",
    "工业互联网": "计算机",
    "工业互联网,人工智能": "计算机",
    "互联网信息服务": "计算机",
    "互联网平台": "计算机",
    "互联网平台企业": "计算机",
    "算力基础设施": "计算机",
    "数字经济": "计算机",
    "数字金融": "计算机",
    "银行业,保险业": "计算机",
    "消费": "计算机",  # 数字消费相关
    "服务业": "计算机",
    "科技创新": "计算机",
    "全社会,民生": "计算机",
    "数字技术,产业数字化": "计算机",

    # === 医药生物相关 ===
    "中医药": "医药生物",
    "医疗": "医药生物",
    "生物医药": "医药生物",
    "医药管理": "医药生物",
    "生物经济": "医药生物",
    "生物基材料": "医药生物",
    "生物柴油": "医药生物",
    "农林生物质发电": "公用事业",  # 发电类归公用事业更合适
    "医疗器械": "医药生物",
    "制药": "医药生物",
    "医疗服务": "医药生物",

    # === 商业贸易/消费相关 ===
    "消费市场,汽车流通": "商业贸易",
    "商业贸易": "商业贸易",
    "零售": "商业贸易",

    # === 非银金融/投资相关 ===
    "投资": "非银金融",
    "对外开放": "非银金融",
    "金融": "非银金融",
    "保险": "非银金融",

    # === 其他 ===
    "综合": "综合",
    "电池,新能源汽车,锂电材料,动力电池": "汽车",
}


def map_industry(industries_value):
    """
    将 industries 字段映射到申万一级行业
    支持字符串或列表格式
    """
    # 处理列表格式：取第一个元素（如果非空），否则返回 '综合'
    if isinstance(industries_value, list):
        if not industries_value:
            return "综合"
        industries_value = industries_value[0]

    # 字符串格式：直接映射
    if industries_value in INDUSTRY_MAPPING:
        return INDUSTRY_MAPPING[industries_value]

    # 尝试模糊匹配：如果包含关键词
    keywords_mapping = {
        "汽车": "汽车",
        "新能源": "电气设备",
        "电池": "汽车",
        "储能": "电气设备",
        "风电": "电气设备",
        "光伏": "电气设备",
        "电力": "电气设备",
        "电网": "电气设备",
        "人工智能": "计算机",
        "数字": "计算机",
        "互联网": "计算机",
        "软件": "计算机",
        "数据": "计算机",
        "算力": "计算机",
        "医药": "医药生物",
        "生物": "医药生物",
        "医疗": "医药生物",
        "中医": "医药生物",
    }

    for keyword, mapped in keywords_mapping.items():
        if keyword in industries_value:
            print(f"   ⚠️ 模糊匹配: '{industries_value}' → {mapped}")
            return mapped

    # 兜底：返回原值（或'综合'）
    print(f"   ⚠️ 未匹配: '{industries_value}' → 综合")
    return "综合"


def main():
    # 读取模型导出的数据
    input_file = r'D:\policy_extractor\data\raw\llm_labeled.json'

    with open(input_file, 'r', encoding='utf-8') as f:
        policies = json.load(f)

    print(f"📋 原始数据: {len(policies)} 条")

    # 统计未匹配的行业（用于调试）
    unmatched = set()

    # 重新编号并映射行业
    new_policies = []
    for i, p in enumerate(policies, 1):
        # 获取 industries 字段（可能是字符串或列表）
        industries_raw = p.get('industries', '综合')

        # 映射到申万一级
        mapped_industry = map_industry(industries_raw)

        # 记录未匹配的
        if mapped_industry == "综合" and industries_raw != "综合":
            if isinstance(industries_raw, list):
                unmatched.add(industries_raw[0] if industries_raw else "空")
            else:
                unmatched.add(industries_raw)

        new_policy = {
            'id': i,
            'title': p.get('title', ''),
            'date': p.get('date', ''),
            'content': p.get('content', ''),
            'original_industry': p.get('industry', ''),      # 原有的 industry 字段
            'direction': p.get('direction', '中性'),         # 保留原始值
            'intensity': p.get('intensity', '中'),           # 保留原始值
            'timeline': p.get('timeline', '短期'),           # 保留原始值
            'industries': mapped_industry                     # 映射后的申万行业
        }
        new_policies.append(new_policy)

        print(f"[{i}] {p.get('title', '')[:40]} → {mapped_industry}")

    # 输出未匹配的行业列表（用于后续补充映射）
    if unmatched:
        print(f"\n⚠️ 未匹配的 industries 值 ({len(unmatched)} 个):")
        for u in sorted(unmatched):
            print(f"   - '{u}'")

    # 保存结果
    output_file = r'D:\policy_extractor\data\annotated\llm_labeled_converted.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(new_policies, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 处理完成！共 {len(new_policies)} 条")
    print(f"   保存位置: {output_file}")

    # 统计行业分布
    industry_count = {}
    for p in new_policies:
        ind = p['industries']
        industry_count[ind] = industry_count.get(ind, 0) + 1

    print("\n📊 行业分布:")
    for ind, count in sorted(industry_count.items(), key=lambda x: x[1], reverse=True):
        print(f"   {ind}: {count} 条")


if __name__ == '__main__':
    main()