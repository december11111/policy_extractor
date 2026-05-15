# -*- coding: utf-8 -*-
# @Description: 按行业分类收集政策链接

import json
import os

# 行业配置
INDUSTRY_CONFIG = {
    "汽车": {
        "keywords": ["汽车", "新能源汽车", "以旧换新", "充电桩", "电动车", "汽车消费", "汽车下乡", "购置税"],
    },
    "电气设备": {
        "keywords": ["新能源", "光伏", "风电", "电池", "储能", "氢能", "电力", "电网", "消纳"],
    },
    "计算机": {
        "keywords": ["人工智能", "AI", "大数据", "软件", "数字经济", "数字化转型", "工业互联网", "算力"],
    },
    "医药生物": {
        "keywords": ["医药", "医疗", "生物", "医疗器械", "创新药", "医保", "中医药", "药品"],
    }
}


def create_collection_template():
    """创建按行业分类的链接收集模板"""

    template = {
        "description": "按行业分类收集政策链接",
        "instructions": [
            "1. 打开国务院政策库: http://www.gov.cn/zhengce/zhengcewenjianku/index.htm",
            "2. 在搜索框中输入关键词，搜索相关政策",
            "3. 右键点击政策标题，复制链接地址",
            "4. 将链接粘贴到对应行业的 urls 列表中"
        ],
        "industries": {}
    }

    for industry, config in INDUSTRY_CONFIG.items():
        template["industries"][industry] = {
            "keywords": config["keywords"],
            "target": config["target"],
            "current": 0,
            "urls": []
        }

    output_file = r'D:\policy_extractor\data\raw\industry_links_template.json'
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(template, f, ensure_ascii=False, indent=2)

    print(f"✅ 模板已创建: {output_file}")
    print("\n请按以下步骤操作：")
    print("  1. 打开国务院政策库")
    print("  2. 依次搜索每个行业的关键词")
    print("  3. 将政策链接复制到对应行业的 urls 列表中")
    print("  4. 保存文件")


if __name__ == "__main__":
    create_collection_template()