# -*- coding: utf-8 -*-
# @Author: moon
# @Date: 2026/4/5
# @Description: 政策文本爬虫

import requests
from bs4 import BeautifulSoup
import time
import json
# -*- coding: utf-8 -*-
# @Description: 政策关键词-申万行业映射表

import json
import os


class IndustryMapper:
    """政策-行业映射器"""

    # 申万一级行业（31个）
    SHENWAN_INDUSTRIES = [
        "农林牧渔", "采掘", "化工", "钢铁", "有色金属", "建筑材料",
        "机械设备", "电子", "计算机", "传媒", "通信", "银行",
        "非银金融", "汽车", "家用电器", "纺织服装", "食品饮料",
        "医药生物", "公用事业", "交通运输", "房地产", "商业贸易",
        "休闲服务", "电气设备", "国防军工", "综合"
    ]

    # 关键词-行业映射表（基于《战略性新兴产业分类》等）
    KEYWORD_MAP = {
        # 新能源/电气设备
        "新能源": ["电气设备"], "光伏": ["电气设备"], "风电": ["电气设备"],
        "电池": ["电气设备"], "储能": ["电气设备"], "氢能": ["电气设备"],
        "碳中和": ["电气设备", "环保"], "碳达峰": ["电气设备", "环保"],

        # 半导体/电子
        "半导体": ["电子"], "芯片": ["电子"], "集成电路": ["电子"],
        "光刻机": ["电子"], "第三代半导体": ["电子"],

        # 人工智能/计算机
        "人工智能": ["计算机"], "AI": ["计算机"], "大模型": ["计算机"],
        "云计算": ["计算机"], "大数据": ["计算机"], "区块链": ["计算机"],

        # 通信
        "5G": ["通信"], "6G": ["通信"], "通信": ["通信"],

        # 金融
        "银行": ["银行"], "保险": ["非银金融"], "证券": ["非银金融"],
        "基金": ["非银金融"], "融资": ["非银金融"], "信贷": ["银行"],

        # 汽车
        "新能源汽车": ["汽车"], "电动汽车": ["汽车"], "智能网联汽车": ["汽车", "计算机"],
        "充电桩": ["汽车", "电气设备"],

        # 医药
        "生物医药": ["医药生物"], "创新药": ["医药生物"], "医疗器械": ["医药生物"],

        # 农业
        "种业": ["农林牧渔"], "粮食安全": ["农林牧渔"], "乡村振兴": ["农林牧渔"],

        # 外贸
        "跨境电商": ["商业贸易"], "出口": ["商业贸易"], "自贸区": ["商业贸易"],

        # 工业
        "工业母机": ["机械设备"], "机器人": ["机械设备"], "高端装备": ["机械设备"],

        # 新材料
        "新材料": ["化工", "有色金属"], "稀土": ["有色金属"],

        # 环保
        "环保": ["环保"], "污染防治": ["环保"], "绿色低碳": ["环保", "电气设备"],

        # 军工
        "军工": ["国防军工"], "航天": ["国防军工"], "航空": ["国防军工"],
    }

    def __init__(self):
        self.map = self.KEYWORD_MAP
        self.industry_keywords = self._build_reverse_map()

    def _build_reverse_map(self):
        """构建行业->关键词反向映射"""
        reverse = {}
        for industry in self.SHENWAN_INDUSTRIES:
            reverse[industry] = []
        for keyword, industries in self.map.items():
            for ind in industries:
                if ind in reverse:
                    reverse[ind].append(keyword)
        return reverse

    def map_policy_to_industries(self, policy_text):
        """将政策文本映射到申万行业"""
        matched_industries = set()
        policy_lower = policy_text.lower()

        for keyword, industries in self.map.items():
            if keyword.lower() in policy_lower:
                for ind in industries:
                    matched_industries.add(ind)

        return list(matched_industries)

    def generate_signal_matrix(self, policies):
        """生成行业-政策信号矩阵"""
        matrix = []
        for policy in policies:
            industries = self.map_policy_to_industries(
                policy.get('title', '') + ' ' + policy.get('content', '')
            )
            for industry in industries:
                matrix.append({
                    '行业': industry,
                    '政策标题': policy.get('title', ''),
                    '政策方向': policy.get('direction', ''),
                    '政策力度': policy.get('intensity', ''),
                    '实施时间': policy.get('timeline', ''),
                    '发布时间': policy.get('date', ''),
                    '信号强度': self.calculate_signal_strength(policy)
                })
        return matrix

    def calculate_signal_strength(self, policy):
        """计算信号强度"""
        direction_score = {'扶持': 1, '中性': 0, '限制': -1}
        intensity_weight = {'强': 1.0, '中': 0.6, '弱': 0.3}
        timeline_weight = {'短期': 1.0, '中期': 0.7, '长期': 0.4}

        score = (direction_score.get(policy.get('direction', '中性'), 0) *
                 intensity_weight.get(policy.get('intensity', '中'), 0.6) *
                 timeline_weight.get(policy.get('timeline', '短期'), 1.0))
        return round(score, 3)


# 测试
if __name__ == '__main__':
    mapper = IndustryMapper()
    test_policy = {
        'title': '国务院关于同意河北雄安高新技术产业开发区升级为国家高新技术产业开发区的批复',
        'content': '同意河北雄安高新技术产业开发区升级为国家高新技术产业开发区',
        'direction': '扶持',
        'intensity': '强',
        'timeline': '短期'
    }
    industries = mapper.map_policy_to_industries(test_policy['title'] + ' ' + test_policy['content'])
    print(f"匹配行业: {industries}")
    print(f"信号强度: {mapper.calculate_signal_strength(test_policy)}")