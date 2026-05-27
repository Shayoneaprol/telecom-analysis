# 电信用户行为分析系统

## 项目概述

本系统是一个基于大数据技术的电信用户行为分析平台，包含以下核心模块：

1. **大数据环境**：Hadoop HDFS + Spark
2. **数据存储**：MySQL数据库
3. **Spark分析**：Scala编写的数据分析程序
4. **Web应用**：用户注册/登录及可视化仪表盘

## 目录结构

```
telecom-analysis/
├── database/           # 数据库初始化脚本
│   └── init.sql        # MySQL建表语句和维表数据
├── spark/              # Spark分析程序
│   └── UserBehaviorAnalysis.scala  # Scala分析程序
├── web/                # Web应用
│   ├── app.js          # Node.js后端API
│   ├── package.json    # 项目依赖配置
│   └── views/          # EJS视图模板
│       ├── login.ejs       # 登录页面
│       └── dashboard.ejs   # 仪表盘页面
├── datasets/           # 示例数据集
│   └── user_behavior_sample.csv
└── README.md
```

## 安装与运行步骤

### 1. 环境准备

确保已安装：
- Hadoop 2.7.1
- Spark 2.3.3
- MySQL 8.0+
- Node.js 18+

### 2. 数据库初始化

```bash
mysql -u root -p < database/init.sql
```

### 3. 上传数据集到HDFS

```bash
hdfs dfs -mkdir -p /user/hadoop/telecom_data
hdfs dfs -put datasets/user_behavior_sample.csv /user/hadoop/telecom_data/
```

### 4. 运行Spark分析程序

```bash
spark-submit \
  --class UserBehaviorAnalysis \
  --master local[*] \
  spark/UserBehaviorAnalysis.jar
```

### 5. 启动Web应用

```bash
cd web
npm install
npm start
```

访问 http://localhost:3000

## 功能特性

### 用户认证
- 用户注册
- 用户登录（JWT认证）

### 数据可视化仪表盘
- 用户渠道趋势分析（折线图）
- 用户请求方式对比（柱状图）
- 用户渠道占比（饼图）

## 数据库结构

### 数据表
- `user` - 系统用户表
- `sum` - 用户汇总表
- `detail` - 用户明细表
- `cleanMap` - 原始明细表
- `t_dim_area` - 区域维表
- `t_dim_channel` - 渠道维表
- `t_dim_requesttype` - 请求类型维表

### 视图
- `v_area_channel` - 区域渠道分析
- `v_area_requesttype` - 区域请求类型分析
- `v_channelno` - 渠道占比分析
- `v_user_login` - 用户登录详情
- `v_user_detail` - 用户明细详情

## API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/register` | POST | 用户注册 |
| `/api/login` | POST | 用户登录 |
| `/api/dashboard/area_channel` | GET | 获取区域渠道数据 |
| `/api/dashboard/area_requesttype` | GET | 获取区域请求类型数据 |
| `/api/dashboard/channelno` | GET | 获取渠道占比数据 |