# ==========================================
# 导入模块区：准备我们需要的“工具箱”
# ==========================================
import streamlit as st      # 网页开发库
import akshare as ak       # 金融接口库
import pandas as pd        # 数据处理库
import plotly.graph_objects as go  # 动态绘图库

# ==========================================
# 1. 网页基础设置
# ==========================================
st.set_page_config(page_title="AI股票监控看板", layout="wide")

st.title('📊 A股/港股实时监控看板')

# --- 侧边栏交互区 ---
st.sidebar.header('🔍 查询参数')
# 获取股票代码
symbol = st.sidebar.text_input('输入股票代码 (如 600519)', '600519')
# 获取查看天数（动态滑块）
days = st.sidebar.slider('选择查看天数', min_value=10, max_value=365, value=100)

# ==========================================
# 2. 数据获取与处理函数
# ==========================================
@st.cache_data
def get_china_data(code):
    """
    负责下载并清洗数据
    """
    try:
        # 1. 下载原始数据
        df = ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")
        
        # 2. 重命名列名，方便后续代码识别
        df = df.rename(columns={
            "日期": "Date", "开盘": "Open", "收盘": "Close", 
            "最高": "High", "最低": "Low", "成交量": "Volume"
        })
        
        # 3. 转换日期格式
        df['Date'] = pd.to_datetime(df['Date'])
        return df
    except Exception as e:
        return None

# ==========================================
# 3. 页面渲染逻辑
# ==========================================
# 第一步：获取数据
df = get_china_data(symbol)

# 第二步：判断数据是否存在
if df is not None and not df.empty:
    
    # 【核心逻辑】：根据滑块选定的天数，截取最后的数据
    display_df = df.tail(days) 
    
    # --- A. 指标卡部分 ---
    last_row = display_df.iloc[-1]           # 最新一天
    prev_close = df.iloc[-(days+1)]['Close'] if len(df) > days else df.iloc[0]['Close'] # 动态计算起点价
    change_pct = (last_row['Close'] - prev_close) / prev_close * 100

    c1, c2, c3 = st.columns(3)
    c1.metric("当前价格", f"¥{last_row['Close']:.2f}", f"{change_pct:.2f}% (选定周期内)")
    c2.metric("期间最高价", f"¥{display_df['High'].max():.2f}")
    c3.metric("当前成交量", f"{last_row['Volume']:,.0f}")

    # --- B. 绘制交互式 K 线图 ---
    st.subheader(f'价格走势图 (最近 {days} 个交易日)')
    
    fig = go.Figure(data=[go.Candlestick(
        x=display_df['Date'],
        open=display_df['Open'],
        high=display_df['High'],
        low=display_df['Low'],
        close=display_df['Close'],
        name='K线'
    )])
    
    # 设置图表样式：深色模式、高度、隐藏底部滑动条(可选)
    fig.update_layout(
        template="plotly_dark", 
        height=600, 
        xaxis_rangeslider_visible=True,
        margin=dict(l=10, r=10, t=30, b=10)
    )
    
    # 将图表显示在网页上
    st.plotly_chart(fig, use_container_width=True)
    
    # --- C. 调试区：显示底层数据表 ---