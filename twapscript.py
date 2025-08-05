import requests
from datetime import datetime, timezone
import pandas as pd

BASE = "https://fapi.binance.com"
ENDP = "/fapi/v1/indexPriceKlines"

def fetch(pair, interval, start=None, end=None, limit=30):
    """Fetch price data from Binance API"""
    params = {"pair": pair, "interval": interval, "limit": limit}
    if start:
        params["startTime"] = start
    if end:
        params["endTime"] = end
    
    resp = requests.get(BASE + ENDP, params=params)
    resp.raise_for_status()
    return resp.json()

def parse(data):
    """Parse the raw API response into a cleaner format"""
    out = []
    for k in data:
        t0, o, h, l, c = k[0], k[1], k[2], k[3], k[4]
        out.append({
            "date": datetime.utcfromtimestamp(t0/1000).strftime("%d-%m-%Y:%H-%M-%S"),
            "close": float(c)
        })
    return out

def calculate_twap(pair, start_date, end_date):
    """Calculate TWAP between two specific dates"""
    # Convert dates to timestamps (milliseconds)
    start_ts = int(start_date.timestamp() * 1000)
    end_ts = int(end_date.timestamp() * 1000)
    
    raw = fetch(pair, "1h", start=start_ts, end=end_ts, limit=1000)
    
    if not raw:
        print("No data received from API")
        return None
    
    data = pd.DataFrame(parse(raw))
    data['date'] = pd.to_datetime(data['date'], format="%d-%m-%Y:%H-%M-%S", utc=True)
    data.set_index("date", inplace=True)
    
    filtered_data = data[start_date:end_date]
    
    if filtered_data.empty:
        print(f"No data found for the specified date range: {start_date} to {end_date}")
        return None
    
    twap = filtered_data['close'].mean()
    
    print(f"\nData points retrieved: {len(filtered_data)}")
    print(f"Date range: {filtered_data.index.min()} to {filtered_data.index.max()}")
    print(f"TWAP for {pair} from {start_date} to {end_date}: ${twap:.6f}")
    
    return twap, filtered_data

if __name__ == "__main__":
    # Define your custom date range
    start_date = datetime(2025, 7, 21, tzinfo=timezone.utc)
    end_date = datetime(2025, 8, 4, tzinfo=timezone.utc)
    
    print(f"Calculating TWAP for XTZ/USDT")
    print(f"From: {start_date}")
    print(f"To: {end_date}")
    
    # Calculate TWAP
    result = calculate_twap("XTZUSDT", start_date, end_date)
    
    if result:
        twap, data = result
        print(f"\nFirst few data points:")
        print(data.head())
        print(f"\nLast few data points:")
        print(data.tail())