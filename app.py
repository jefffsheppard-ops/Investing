
import streamlit as st
import yfinance as yf
import pandas as pd
import datetime

st.set_page_config(page_title="Volume Spike Tracker", layout="wide")
st.title("📈 S&P 500 & Nasdaq Volume Spike Tracker")

# Auto-refresh every 24 hours
from streamlit_autorefresh import st_autorefresh
st_autorefresh(interval=86400*1000, limit=None, key="daily_refresh")

# Function to get tickers from Wikipedia
@st.cache_data(ttl=86400)
def get_tickers():
    sp500 = pd.read_html("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies")[0]
    sp500_tickers = sp500['Symbol'].tolist()
    nasdaq100 = pd.read_html("https://en.wikipedia.org/wiki/Nasdaq-100")[4]
    nasdaq100_tickers = nasdaq100['Ticker'].tolist()
    all_tickers = list(set(sp500_tickers + nasdaq100_tickers))
    return all_tickers

tickers = get_tickers()
st.write(f"Tracking {len(tickers)} tickers...")

def get_volume_data(tickers):
    data_list = []
    for ticker in tickers:
        try:
            hist = yf.Ticker(ticker).history(period="1mo")
            current_volume = hist['Volume'].iloc[-1]
            avg_volume = hist['Volume'].mean()
            volume_jump = (current_volume - avg_volume) / avg_volume
            data_list.append({
                "Ticker": ticker,
                "Current Volume": current_volume,
                "30-Day Avg Volume": round(avg_volume, 2),
                "% Volume Jump": round(volume_jump * 100, 2)
            })
        except Exception as e:
            st.warning(f"Failed to fetch {ticker}: {e}")
    return pd.DataFrame(data_list)

with st.spinner("Fetching volume data..."):
    df = get_volume_data(tickers)

spikes = df[df["% Volume Jump"] >= 100].sort_values("% Volume Jump", ascending=False)

st.subheader("📊 Stocks with ≥100% Volume Jump")
st.dataframe(spikes, use_container_width=True)
st.write("Last updated:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

csv = spikes.to_csv(index=False)
st.download_button(
    label="Download CSV",
    data=csv,
    file_name="volume_spikes.csv",
    mime="text/csv"
)
