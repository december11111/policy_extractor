# -*- coding: utf-8 -*-
# @Description: 按行业批量抓取政策正文（增强版：完整正文+日期）

import requests
import json
import time
import os
import re
from bs4 import BeautifulSoup


class BatchCrawler:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8',
        }
        self.delay = 2

    def fetch_page(self, url):
        """抓取页面"""
        time.sleep(self.delay)
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.encoding = 'utf-8'
            return response.text if response.status_code == 200 else None
        except Exception as e:
            print(f"  请求失败: {e}")
            return None

    def extract_content(self, html):
        """提取完整正文（增强版）"""
        soup = BeautifulSoup(html, 'html.parser')

        # 移除脚本和样式
        for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()

        # 多种正文选择器
        selectors = [
            '.article', '.content', '.detail', '.text',
            '#article', '#content', '#detail',
            '.TRS_Editor', '.main-text', '.policy-content',
            'div.Article', 'div.Content'
        ]

        for selector in selectors:
            elements = soup.select(selector)
            if elements:
                text = elements[0].get_text(strip=True)
                if len(text) > 500:
                    return text

        # 提取所有段落
        paragraphs = soup.find_all('p')
        if paragraphs:
            text = '\n'.join([p.get_text(strip=True) for p in paragraphs])
            if len(text) > 500:
                return text

        # 提取body文本
        body = soup.find('body')
        if body:
            text = body.get_text(strip=True)
            if len(text) > 500:
                return text

        return ""

    def extract_date(self, html):
        """提取发布日期（增强版）"""
        soup = BeautifulSoup(html, 'html.parser')

        # 方法1：常见日期标签
        date_selectors = [
            '.date', '.time', '.publish-time', '.pub-time',
            '.info', '.article-info', '.meta',
            '#date', '#time', '#publish-time',
            '.发布时间', '.发布日期'
        ]

        for selector in date_selectors:
            elements = soup.select(selector)
            if elements:
                text = elements[0].get_text(strip=True)
                date = self._parse_date(text)
                if date:
                    return date

        # 方法2：meta标签
        meta_tags = [
            ('meta[name="publishdate"]', 'content'),
            ('meta[name="pubdate"]', 'content'),
            ('meta[name="date"]', 'content'),
            ('meta[property="article:published_time"]', 'content'),
        ]

        for tag, attr in meta_tags:
            meta = soup.select_one(tag)
            if meta and meta.get(attr):
                date = self._parse_date(meta[attr])
                if date:
                    return date

        # 方法3：正则匹配
        date_patterns = [
            r'(\d{4}年\d{1,2}月\d{1,2}日)',
            r'(\d{4}-\d{1,2}-\d{1,2})',
            r'(\d{4}/\d{1,2}/\d{1,2})',
            r'发布日期[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日)',
            r'发布时间[：:]\s*(\d{4}-\d{1,2}-\d{1,2})',
        ]

        for pattern in date_patterns:
            match = re.search(pattern, html)
            if match:
                date_str = match.group(1)
                return self._normalize_date(date_str)

        return ""

    def _parse_date(self, text):
        """从文本中解析日期"""
        patterns = [
            r'(\d{4}年\d{1,2}月\d{1,2}日)',
            r'(\d{4}-\d{1,2}-\d{1,2})',
            r'(\d{4}/\d{1,2}/\d{1,2})',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return self._normalize_date(match.group(1))
        return ""

    def _normalize_date(self, date_str):
        """统一日期格式为 YYYY-MM-DD"""
        date_str = date_str.replace('年', '-').replace('月', '-').replace('日', '')
        date_str = date_str.replace('/', '-')
        # 确保两位月份和日期
        parts = date_str.split('-')
        if len(parts) == 3:
            parts[1] = parts[1].zfill(2)
            parts[2] = parts[2].zfill(2)
            return '-'.join(parts)
        return date_str

    def extract_title(self, html):
        """提取标题"""
        soup = BeautifulSoup(html, 'html.parser')
        title_elem = soup.find('h1') or soup.find('title')
        if title_elem:
            title = title_elem.get_text(strip=True)
            # 去除网站名称后缀
            title = re.sub(r'[_\|\-].*$', '', title)
            return title[:150]
        return ""

    def crawl_industry_policies(self, industry, urls):
        """抓取某个行业的所有政策"""
        policies = []

        print(f"\n📊 开始抓取 {industry} 行业 ({len(urls)} 条)")

        for i, url in enumerate(urls, 1):
            print(f"  [{i}/{len(urls)}] 抓取中...")

            html = self.fetch_page(url)
            if not html:
                continue

            content = self.extract_content(html)
            if len(content) < 300:
                print(f"    正文过短({len(content)}字)，跳过")
                continue

            date = self.extract_date(html)
            title = self.extract_title(html)

            policy = {
                'url': url,
                'title': title,
                'date': date,
                'content': content,
                'content_length': len(content),
                'industry': industry
            }
            policies.append(policy)

            date_info = f", 日期: {date}" if date else ", 日期: 未提取"
            print(f"    成功，正文长度: {len(content)}字{date_info}")

        return policies


def main():
    print("=" * 60)
    print("按行业批量抓取政策（增强版）")
    print("=" * 60)

    # 读取链接模板
    template_file = r'D:\policy_extractor\data\raw\industry_links_template.json'

    if not os.path.exists(template_file):
        print(f"❌ 找不到文件: {template_file}")
        print("请先运行 collect_by_industry.py")
        return

    with open(template_file, 'r', encoding='utf-8') as f:
        template = json.load(f)

    industries = template.get('industries', {})

    crawler = BatchCrawler()
    all_policies = []

    for industry, data in industries.items():
        urls = data.get('urls', [])
        if not urls:
            print(f"\n⚠️ {industry} 行业没有链接，跳过")
            continue

        policies = crawler.crawl_industry_policies(industry, urls)
        all_policies.extend(policies)

        print(f"\n  ✅ {industry} 行业抓取完成，共 {len(policies)} 条")

    # 保存所有政策
    output_file = r'D:\policy_extractor\data\raw\industry_policies.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_policies, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 60)
    print(f"✅ 抓取完成！共 {len(all_policies)} 条政策")
    print(f"   保存位置: {output_file}")

    # 统计
    print("\n📊 统计:")
    by_industry = {}
    no_date = 0
    for p in all_policies:
        ind = p['industry']
        by_industry[ind] = by_industry.get(ind, 0) + 1
        if not p.get('date'):
            no_date += 1

    print("   按行业:")
    for ind, count in by_industry.items():
        print(f"     {ind}: {count} 条")
    print(f"   缺少日期: {no_date} 条")


if __name__ == '__main__':
    main()