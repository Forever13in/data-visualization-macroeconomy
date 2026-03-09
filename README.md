# 经济数据分析平台

基于 Streamlit、Pandas 和 Plotly 构建的宏观经济数据可视化分析平台。

## 功能特点

- **财政税收分析**: 月度税收趋势、同比增长率分析
- **省级GDP分析**: 省份GDP排名、年度对比趋势
- **CPI指数分析**: 价格指数趋势、分布统计
- **自动数据处理**: GBK编码支持、自动清洗和转换

## 技术栈

- **Python 3.11+**
- **Streamlit** - Web UI框架
- **Pandas** - 数据处理
- **Plotly** - 交互式可视化
- **NumPy** - 数值计算

## 项目结构

```
data_visualization_marcoeconomy/
├── data/
│   ├── tax_per_mon_2012A.csv  # 财政税收月度数据
│   ├── gdp_per_province.csv    # 省级GDP数据
│   └── cpi_per_mon_2012A.csv   # CPI月度数据
├── src/
│   ├── __init__.py
│   ├── data_loader.py      # 通用数据加载
│   ├── data_processor.py   # 经济数据处理
│   ├── data_analysis.py    # 统计分析函数
│   ├── visualization.py    # Plotly图表生成
│   └── dashboard.py        # Streamlit UI控制器
├── tests/
│   └── __init__.py
├── app.py                  # 主入口
├── requirements.txt        # Python依赖
└── README.md
```

## 安装

### 1. 进入项目目录

```bash
cd data_visualization_marcoeconomy
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

## 运行

```bash
streamlit run app.py
```

应用将在浏览器中打开 `http://localhost:8501`

## 数据集说明

### 1. 财政税收数据 (tax_per_mon_2012A.csv)

| 字段 | 说明 |
|------|------|
| date | 日期（年月）|
| tax_revenue | 累计税收收入（亿元）|
| tax_growth | 同比增长率（%）|

**时间范围**: 2012年 - 2025年

### 2. 省级GDP数据 (gdp_per_province.csv)

| 字段 | 说明 |
|------|------|
| province | 省份名称 |
| year | 年份 |
| gdp | GDP（亿元）|

**时间范围**: 2006年 - 2025年

### 3. CPI数据 (cpi_per_mon_2012A.csv)

| 字段 | 说明 |
|------|------|
| date | 日期（年月）|
| cpi | 居民消费价格指数（上年同月=100）|

**时间范围**: 2021年 - 2025年

## 使用指南

### 财政税收分析

1. 从侧边栏选择 `tax_per_mon_2012A.csv`
2. 查看关键指标：最新月份数据、累计税收、同比增长
3. 分析年度税收趋势对比
4. 查看同比增长率变化

### 省级GDP分析

1. 从侧边栏选择 `gdp_per_province.csv`
2. 选择年份查看各省GDP排名
3. 选择省份进行年度趋势对比
4. 查看详细数据表格

### CPI指数分析

1. 从侧边栏选择 `cpi_per_mon_2012A.csv`
2. 查看CPI变化趋势
3. 分析CPI分布和月度统计
4. 与基准线（100）对比

## 数据处理模块

```python
from src.data_processor import load_tax_data, load_gdp_data, load_cpi_main

# 加载税收数据
tax_df = load_tax_data()
# 列: date, tax_revenue, tax_growth

# 加载GDP数据
gdp_df = load_gdp_data()
# 列: province, year, gdp

# 加载CPI数据
cpi_df = load_cpi_main()
# 列: date, cpi
```

## 依赖

```
streamlit>=1.28.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.17.0
matplotlib>=3.7.0
seaborn>=0.12.0
scikit-learn>=1.3.0
```

## 数据来源

所有数据来源于国家统计局官方网站。

## License

MIT License
