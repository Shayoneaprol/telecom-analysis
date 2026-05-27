#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地数据分析与可视化脚本 - 不依赖Spark/HDFS/MySQL环境
直接读取data目录下的txt文件，并使用Matplotlib生成可视化图表
"""

import json
import os
import glob
import pandas as pd
import matplotlib.pyplot as plt

# 设置中文字体，防止图表中文乱码 (Windows系统使用SimHei，Mac系统可改为 Arial Unicode MS)
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')

def parse_json_line(line, filename):
    """解析单行JSON数据"""
    try:
        data = json.loads(line)
        area = int(data.get('areacode', 0))
        request_type = int(data.get('requesttype', 0))
        request_info = data.get('requestinfo', '')
        login_time = data.get('requesttime', '')
        ip = data.get('requestip', '')

        channel = 0
        if request_info:
            try:
                info = json.loads(request_info)
                channel = int(info.get('channelno', 0))
            except:
                channel = 0

        user_id = ''.join(filter(str.isdigit, os.path.splitext(filename)[0]))
        user_id = int(user_id) if user_id else 0

        return {
            'user_id': user_id,
            'login_time': login_time,
            'ip': ip,
            'area': area,
            'request_type': request_type,
            'channel': channel
        }
    except Exception as e:
        return None

def load_data():
    """加载所有数据文件并返回DataFrame"""
    all_records = []
    txt_files = glob.glob(os.path.join(DATA_DIR, '*.txt'))

    print(f"Found {len(txt_files)} data files")

    for filepath in txt_files:
        filename = os.path.basename(filepath)
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    record = parse_json_line(line, filename)
                    if record and record['user_id'] > 0:
                        all_records.append(record)

    print(f"Loaded {len(all_records)} records")
    return pd.DataFrame(all_records)

def visualize_data(df):
    """使用Matplotlib生成可视化图表"""
    if df.empty:
        print("No data to visualize!")
        return

    print("\nGenerating charts...")

    # 图表 1: 用户登录次数分布 (Top 20)
    plt.figure(figsize=(12, 6))
    login_counts = df['user_id'].value_counts().head(20).sort_values(ascending=True)
    login_counts.plot(kind='barh', color='skyblue')
    plt.title('用户登录次数排行 (Top 20)')
    plt.xlabel('登录次数')
    plt.ylabel('用户ID')
    plt.tight_layout()
    plt.savefig('chart_user_login_rank.png', dpi=300)
    plt.close()
    print("  Saved: chart_user_login_rank.png")

    # 图表 2: 不同区域(area)的数据量占比
    plt.figure(figsize=(8, 8))
    area_counts = df['area'].value_counts()
    area_counts.plot(kind='pie', autopct='%1.1f%%', startangle=90, cmap='Pastel2')
    plt.title('不同区域(area)数据量占比')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig('chart_area_distribution.png', dpi=300)
    plt.close()
    print("  Saved: chart_area_distribution.png")

    # 图表 3: 请求类型(request_type)分布
    plt.figure(figsize=(10, 6))
    request_type_counts = df['request_type'].value_counts().sort_index()
    request_type_counts.plot(kind='bar', color='lightcoral')
    plt.title('请求类型(request_type)分布')
    plt.xlabel('请求类型')
    plt.ylabel('数量')
    plt.xticks(rotation=0)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('chart_request_type.png', dpi=300)
    plt.close()
    print("  Saved: chart_request_type.png")

def main():
    print("=" * 50)
    print("Telecom User Behavior Analysis & Visualization")
    print("=" * 50)

    # 加载数据并转为Pandas DataFrame
    df = load_data()
    if df.empty:
        print("No data loaded!")
        return

    print(f"\nSummary:")
    print(f"  Total records: {len(df)}")
    print(f"  Total unique users: {df['user_id'].nunique()}")

    # 生成可视化图表
    visualize_data(df)

    print("\nDone! Please check the generated .png files in the current directory.")

if __name__ == '__main__':
    main()