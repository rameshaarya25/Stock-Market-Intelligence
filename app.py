import streamlit as st
import yfinance as yf
import pandas as pd

st.title("Stock Market Intelligence Platform")

stock_map = {
    "Reliance Industries": "RELIANCE.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "Bharti Airtel": "BHARTIARTL.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "State Bank of India (SBI)": "SBIN.NS",
    "TCS": "TCS.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
    "Larsen & Toubro": "LT.NS",
    "LIC": "LICI.NS",
    "Kotak Mahindra Bank": "KOTAKBANK.NS",
    "Hindustan Unilever": "HINDUNILVR.NS",
    "Sun Pharma": "SUNPHARMA.NS",
    "Infosys": "INFY.NS",
    "Axis Bank": "AXISBANK.NS",
    "Mahindra & Mahindra": "M&M.NS"
}

stock_name = st.selectbox(
    "Select Stock",
    list(stock_map.keys())
)

ticker = stock_map[stock_name]

data = yf.Ticker(ticker).history(period="1y")

if data.empty or len(data) < 30:
    st.error(f"Could not load enough historical data for {stock_name} ({ticker}). Please try again later.")
    st.stop()

# Current values
current_price = data["Close"].iloc[-1]
previous_price = data["Close"].iloc[-2]
change_percent = ((current_price - previous_price) / previous_price) * 100
volume = data["Volume"].iloc[-1]
trend = "Bullish" if current_price > previous_price else "Bearish"

st.metric(
    "Current Price",
    f"₹{current_price:.2f}"
)

st.subheader(f"{stock_name} Stock Data")
st.dataframe(data.tail())

st.subheader("Closing Price Chart")
st.line_chart(data["Close"])

st.subheader("Analysis")
daily_return = ((current_price - previous_price) / previous_price) * 100
st.write(f"Daily Return: {daily_return:.2f}%")

# Moving Averages
st.subheader("50-Day Moving Average")
data["MA50"] = data["Close"].rolling(window=50).mean()
st.line_chart(data[["Close", "MA50"]])

st.subheader("200-Day Moving Average")
data["MA200"] = data["Close"].rolling(window=200).mean()
st.line_chart(data[["Close", "MA200"]])

ma200 = data["MA200"].iloc[-1]

# =========================
# RSI ANALYSIS
# =========================
delta = data["Close"].diff()
gain = delta.where(delta > 0, 0)
loss = -delta.where(delta < 0, 0)

avg_gain = gain.rolling(window=14).mean()
avg_loss = loss.rolling(window=14).mean()

rs = avg_gain / avg_loss
data["RSI"] = 100 - (100 / (1 + rs))
latest_rsi = data["RSI"].iloc[-1]

if latest_rsi > 70:
    status = "Overbought"
elif latest_rsi < 30:
    status = "Oversold"
else:
    status = "Neutral"

st.subheader("RSI Analysis")
st.metric("RSI", f"{latest_rsi:.2f}")
st.write("Status:", status)

# =========================
# VOLATILITY ANALYSIS
# =========================
data["Daily_Return"] = data["Close"].pct_change()
volatility = data["Daily_Return"].std() * 100

if volatility < 1:
    vol_status = "Low"
elif volatility < 2:
    vol_status = "Medium"
else:
    vol_status = "High"

st.subheader("Volatility Analysis")
st.metric(
    label="Volatility (%)",
    value=f"{volatility:.2f}%"
)

if vol_status == "Low":
    st.success(f"🟢 Low Volatility ({volatility:.2f}%)")
elif vol_status == "Medium":
    st.warning(f"🟡 Medium Volatility ({volatility:.2f}%)")
else:
    st.error(f"🔴 High Volatility ({volatility:.2f}%)")

st.subheader("Daily Returns Trend")
st.line_chart(data["Daily_Return"])

st.subheader("Volatility Insight")
if volatility < 1:
    st.write(
        "The stock shows relatively stable price movement with lower risk and smaller day-to-day fluctuations."
    )
elif volatility < 2:
    st.write(
        "The stock exhibits moderate fluctuations and balanced risk characteristics."
    )
else:
    st.write(
        "The stock experiences significant price swings and may be considered high risk."
    )

# =========================
# AUTOMATED INSIGHTS
# =========================
st.subheader("📊 Automated Insights")

insights = []

# Trend Insight
if pd.notna(ma200):
    if current_price > ma200:
        insights.append("📈 Bullish trend detected (Price above MA200)")
    else:
        insights.append("📉 Bearish trend detected (Price below MA200)")

# RSI Insight
if latest_rsi > 70:
    insights.append("⚠ RSI indicates Overbought conditions")
elif latest_rsi < 30:
    insights.append("🟢 RSI indicates Oversold conditions")
else:
    insights.append("RSI is in a healthy range")

# Monthly Performance
monthly_return = (
    (data["Close"].iloc[-1] - data["Close"].iloc[-30])
    / data["Close"].iloc[-30]
) * 100

if monthly_return > 0:
    insights.append(f"📈 Stock gained {monthly_return:.2f}% in the last month")
else:
    insights.append(f"📉 Stock lost {abs(monthly_return):.2f}% in the last month")

# Volume Insight
avg_volume = data["Volume"].mean()
latest_volume = data["Volume"].iloc[-1]

if latest_volume > avg_volume:
    insights.append("Trading volume is above average")
else:
    insights.append("Trading volume is below average")

for insight in insights:
    st.write(insight)

# =========================
# MARKET STATUS
# =========================
st.header("MARKET STATUS")
st.write(f"Current Price: ₹{current_price:.2f}")
st.write(f"Today's Change: {change_percent:.2f}%")
st.write(f"Market Trend: {trend}")
st.write(f"Volume: {volume:,}")
