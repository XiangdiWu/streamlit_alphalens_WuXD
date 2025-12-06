# Alphalens Streamlit 应用部署指南

## 下载数据

下载测试用数据将csv放入data文件下

*data中测试数据下载:*
*链接：https://pan.baidu.com/s/1ZD3gKOj6DlBMIuQg6HccZg?pwd=djpt* 
*提取码：djpt* 

## 环境状态

✅ 虚拟环境已创建
✅ 所有依赖包已安装并修复
✅ 应用可以正常启动

```bash
cd /Users/.../Documents/streamlit_alphalens-main
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 启动应用

### 方法1：直接启动
```bash
source .venv/bin/activate && streamlit run app.py
```

### 方法2：指定端口启动
```bash
source .venv/bin/activate && streamlit run app.py --server.port=8502
```

应用将在浏览器中访问：
- 本地地址: http://localhost:8501
- 网络地址: http://192.168.1.32:8501

## 数据库配置

应用需要连接到 DolphinDB 数据库服务器才能获取因子数据。当前配置：

```python
# data_service/config.py
DB_CONN = {
    "host": "localhost", 
    "port": 8848, 
    "username": "admin", 
    "password": "123456"
}
```

### 运行 DolphinDB 服务器

1. 确保您的系统已安装 DolphinDB
2. 启动 DolphinDB 服务器在端口 8848
3. 确保数据库包含所需的因子表和价格表

### 数据表要求

- 因子表: `DailyFactor` (路径: `dfs://FactorDev`)
- 价格表: `EodPrices` (路径: `dfs://TushareData`)

## 功能模块

应用包含以下模块：

1. **主页** - 应用概览
2. **因子分析** - 单个因子分析
3. **因子对比** - 多因子对比
4. **因子看板** - 因子表现看板 (日度更新)
5. **回测分析** - 回测功能 (开发中)
6. **设置** - 应用设置

## 页面

**主要功能**

![sidebar.png](https://github.com/hugo2046/streamlit_alphalens/blob/dev/img/sidebar.png?raw=true)

**因子分析流程**

![step1.png](https://github.com/hugo2046/streamlit_alphalens/blob/main/img/step1.png?raw=true)

![step2.png](https://github.com/hugo2046/streamlit_alphalens/blob/main/img/step2.png?raw=true)

因子预处理推荐方案：

| 场景     | 推理处理器选择          | 学习处理器选择                               |
| ------ | ---------------- | ------------------------------------- |
| 简单因子   | ZScoreNorm       | DropnaProcessor + ZScoreNorm          |
| 有缺失值   | ZScoreNorm       | DropnaProcessor + Fillna + ZScoreNorm |
| 需要行业中性 | RobustZScoreNorm | CSZFillna + CSZScoreNorm + CSRankNorm |
| 异常值多   | RobustZScoreNorm | ProcessInf + RobustZScoreNorm

![step4_a.png](https://github.com/hugo2046/streamlit_alphalens/blob/main/img/step4_a.png?raw=true)

![step4_b.png](https://github.com/hugo2046/streamlit_alphalens/blob/main/img/step4_b.png?raw=true)

![step4_c.png](https://github.com/hugo2046/streamlit_alphalens/blob/main/img/step4_c.png?raw=true)

**因子对比**

![compare.jpeg](https://github.com/hugo2046/streamlit_alphalens/blob/dev/img/compare.jpeg?raw=true)

**因子看板**

![board.png](https://github.com/hugo2046/streamlit_alphalens/blob/dev/img/board.png?raw=true)

## 故障排除

### 常见问题

1. **DolphinDB 连接错误**
   - 确保 DolphinDB 服务器运行在 localhost:8848
   - 检查用户名密码是否正确

2. **导入错误**
   - 确保虚拟环境已激活
   - 重新安装依赖: `pip install -r requirements.txt`

3. **端口占用**
   - 使用不同端口启动: `streamlit run app.py --server.port=8502`

## 技术栈

- Streamlit - Web 框架
- DolphinDB - 时序数据库
- Alphalens和Analyzer - 因子分析
- Pandas, NumPy - 数据处理
- Plotly - 数据可视化

## 支持

如有问题，请检查：
1. DolphinDB 服务器状态
2. 网络连接
3. 数据表是否存在
4. 虚拟环境是否正确激活