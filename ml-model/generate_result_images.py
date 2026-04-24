"""
=============================================================
  StockZen - Model Result Images & Real-Time Accuracy
=============================================================
  Generates:
    1. Actual vs Predicted price charts (per company)
    2. Model accuracy summary bar chart
    3. Real-time accuracy evaluation (last N days)
    4. Feature importance chart
  
  Outputs saved to: ml-model/results/
=============================================================
"""

import sys
import os
import json
import numpy as np
import pandas as pd
import joblib
import yfinance as yf
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings

warnings.filterwarnings('ignore')

# ─── Paths ───────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(SCRIPT_DIR, '..', 'model')
RESULTS_DIR = os.path.join(SCRIPT_DIR, 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)

# ─── Companies ───────────────────────────────────────────────
COMPANIES = {
    'RELIANCE.BO':   {'name': 'Reliance Industries', 'sector': 'Energy'},
    'TCS.BO':        {'name': 'Tata Consultancy Services', 'sector': 'IT'},
    'WIPRO.BO':      {'name': 'Wipro', 'sector': 'IT'},
    'INFY.BO':       {'name': 'Infosys', 'sector': 'IT'},
    'HDFCBANK.BO':   {'name': 'HDFC Bank', 'sector': 'Bank'},
    'ITC.BO':        {'name': 'ITC Limited', 'sector': 'FMCG'},
    'ICICIBANK.BO':  {'name': 'ICICI Bank', 'sector': 'Bank'},
    'SBIN.BO':       {'name': 'State Bank of India', 'sector': 'Bank'},
    'ADANIENT.BO':   {'name': 'Adani Enterprises', 'sector': 'Miscellaneous'},
    'BHARTIARTL.BO': {'name': 'Bharti Airtel', 'sector': 'Telecom'},
    'TMPV.BO':       {'name': 'Tata Motors Passenger', 'sector': 'Auto'},
}

FEATURE_COLS = [
    'Close', 'High', 'Low', 'Open', 'Volume',
    'sector_close', 'nifty_close',
    'sentiment', 'rsi', 'ema', 'macd',
    'lag_1', 'lag_2', 'lag_3', 'lag_4', 'lag_5',
    'lag_6', 'lag_7', 'lag_8', 'lag_9', 'lag_10',
    'day_of_week', 'month'
]

SECTOR_MAP = {
    'HDFCBANK.BO':  '^NSEBANK',
    'ICICIBANK.BO': '^NSEBANK',
    'SBIN.BO':      '^NSEBANK',
    'RELIANCE.BO':  '^CNXENERGY',
    'TMPV.BO':      '^CNXAUTO',
}

# ─── Style ───────────────────────────────────────────────────
plt.style.use('seaborn-v0_8-darkgrid')
COLORS = {
    'actual': '#2196F3',
    'predicted': '#FF5722',
    'fill': '#BBDEFB',
    'good': '#4CAF50',
    'medium': '#FFC107',
    'bad': '#F44336',
    'bg': '#1a1a2e',
    'text': '#e0e0e0',
    'grid': '#333366',
    'accent1': '#00d2ff',
    'accent2': '#ff6b6b',
}


# ─── Technical Indicators ────────────────────────────────────
def calculate_rsi(data, window=14):
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def calculate_ema(data, window=12):
    return data.ewm(span=window, adjust=False).mean()

def calculate_macd(data, slow=26, fast=12):
    return data.ewm(span=fast, adjust=False).mean() - data.ewm(span=slow, adjust=False).mean()


# ─── Data Fetching ───────────────────────────────────────────
def fetch_close_series(ticker, start, end):
    try:
        d = yf.download(ticker, start=start, end=end, progress=False)
        if d.empty:
            return None
        if isinstance(d.columns, pd.MultiIndex):
            try:
                c = d['Close']
                return c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
            except KeyError:
                return d.iloc[:, 0]
        return d['Close'] if 'Close' in d.columns else d.iloc[:, 0]
    except:
        return None


def get_data(symbol, days=200):
    """Fetch main + context data for Yahoo Finance symbol."""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    df = yf.download(symbol, start=start_date, end=end_date, progress=False)
    if df.empty:
        raise ValueError(f"No data for {symbol}")

    df = df.reset_index()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.loc[:, ~df.columns.duplicated()]

    sector_proxy = SECTOR_MAP.get(symbol)
    sector_idx = fetch_close_series(sector_proxy, start_date, end_date) if sector_proxy else None
    nifty = fetch_close_series("^NSEI", start_date, end_date)

    if sector_idx is None:
        sector_idx = df.set_index('Date')['Close']
    if nifty is None:
        nifty = df.set_index('Date')['Close']

    def merge_series(main_df, series, name):
        if isinstance(series, pd.DataFrame):
            s_df = series.copy()
            s_df.columns = [name]
        else:
            s_df = series.to_frame(name=name)
        if not isinstance(s_df.index, pd.DatetimeIndex):
            s_df.index = pd.to_datetime(s_df.index)
        if not pd.api.types.is_datetime64_any_dtype(main_df['Date']):
            main_df['Date'] = pd.to_datetime(main_df['Date'])
        merged = main_df.merge(s_df, left_on='Date', right_index=True, how='left')
        merged[name] = merged[name].ffill().bfill()
        return merged

    df = merge_series(df, sector_idx, 'sector_close')
    df = merge_series(df, nifty, 'nifty_close')
    return df


def prepare_features_series(df, sentiment_score=0.0):
    """Engineer features for all rows (not just the last)."""
    df = df.copy()
    for c in ['Close', 'High', 'Low', 'Open', 'Volume', 'sector_close', 'nifty_close']:
        df[c] = pd.to_numeric(df[c], errors='coerce')

    df['sentiment'] = float(sentiment_score)
    df['rsi'] = calculate_rsi(df['Close'])
    df['ema'] = calculate_ema(df['Close'], window=12)
    df['macd'] = calculate_macd(df['Close'])

    for i in range(1, 11):
        df[f'lag_{i}'] = df['Close'].shift(i)

    df['day_of_week'] = df['Date'].dt.dayofweek
    df['month'] = df['Date'].dt.month

    df = df.dropna()
    return df


# ─── Chart Generation ────────────────────────────────────────

def generate_actual_vs_predicted_chart(ticker, company_name, dates, actual, predicted, metrics, save_path):
    """Generate a premium actual vs predicted chart."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), height_ratios=[3, 1],
                                     facecolor=COLORS['bg'])
    
    for ax in [ax1, ax2]:
        ax.set_facecolor(COLORS['bg'])
        ax.tick_params(colors=COLORS['text'])
        for spine in ax.spines.values():
            spine.set_color(COLORS['grid'])
    
    # ─ Top: Price Chart ─
    ax1.plot(dates, actual, color=COLORS['accent1'], linewidth=2, label='Actual Price', alpha=0.9)
    ax1.plot(dates, predicted, color=COLORS['accent2'], linewidth=2, label='Predicted Price', 
             linestyle='--', alpha=0.9)
    ax1.fill_between(dates, actual, predicted, alpha=0.15, color=COLORS['accent1'])
    
    ax1.set_title(f'📈 {company_name} ({ticker.split(".")[0]}) — Actual vs Predicted',
                  fontsize=16, fontweight='bold', color=COLORS['text'], pad=15)
    ax1.set_ylabel('Price (₹)', fontsize=12, color=COLORS['text'])
    ax1.legend(loc='upper left', fontsize=11, facecolor=COLORS['bg'], edgecolor=COLORS['grid'],
               labelcolor=COLORS['text'])
    ax1.grid(True, alpha=0.2, color=COLORS['grid'])
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
    ax1.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    
    # Metrics box
    r2_color = COLORS['good'] if metrics['R2'] > 0.8 else (COLORS['medium'] if metrics['R2'] > 0.5 else COLORS['bad'])
    metrics_text = (f"R² = {metrics['R2']:.4f}\n"
                    f"MAE = ₹{metrics['MAE']:.2f}\n"
                    f"RMSE = ₹{metrics['RMSE']:.2f}\n"
                    f"Direction Acc = {metrics['Dir_Acc']:.1f}%")
    props = dict(boxstyle='round,pad=0.6', facecolor=COLORS['bg'], edgecolor=r2_color, alpha=0.9)
    ax1.text(0.98, 0.97, metrics_text, transform=ax1.transAxes, fontsize=10,
             verticalalignment='top', horizontalalignment='right',
             bbox=props, color=COLORS['text'], fontfamily='monospace')
    
    # ─ Bottom: Error Chart ─
    errors = np.array(actual) - np.array(predicted)
    colors_err = [COLORS['good'] if abs(e) < np.std(errors) else COLORS['accent2'] for e in errors]
    ax2.bar(dates, errors, color=colors_err, alpha=0.7, width=0.8)
    ax2.axhline(y=0, color=COLORS['text'], linewidth=0.8, alpha=0.5)
    ax2.set_ylabel('Error (₹)', fontsize=11, color=COLORS['text'])
    ax2.set_xlabel('Date', fontsize=11, color=COLORS['text'])
    ax2.grid(True, alpha=0.2, color=COLORS['grid'])
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
    ax2.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor=COLORS['bg'])
    plt.close()
    print(f"  ✅ Saved: {save_path}")


def generate_summary_chart(all_metrics, save_path):
    """Generate a summary comparison chart across all companies."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12), facecolor=COLORS['bg'])
    
    names = [m['name'] for m in all_metrics]
    r2_vals = [m['R2'] for m in all_metrics]
    mae_vals = [m['MAE'] for m in all_metrics]
    rmse_vals = [m['RMSE'] for m in all_metrics]
    dir_vals = [m['Dir_Acc'] for m in all_metrics]
    
    for ax in axes.flat:
        ax.set_facecolor(COLORS['bg'])
        ax.tick_params(colors=COLORS['text'], labelsize=9)
        for spine in ax.spines.values():
            spine.set_color(COLORS['grid'])
    
    # R² Score
    bar_colors = [COLORS['good'] if v > 0.8 else (COLORS['medium'] if v > 0.5 else COLORS['bad']) for v in r2_vals]
    bars = axes[0, 0].barh(names, r2_vals, color=bar_colors, alpha=0.85, edgecolor='white', linewidth=0.5)
    axes[0, 0].set_title('R² Score (higher = better)', fontsize=13, fontweight='bold', color=COLORS['text'])
    axes[0, 0].set_xlim(-0.5, 1.1)
    axes[0, 0].axvline(x=0.8, color=COLORS['good'], linestyle='--', alpha=0.5, label='Good (>0.8)')
    axes[0, 0].axvline(x=0, color=COLORS['bad'], linestyle='--', alpha=0.5)
    for bar, val in zip(bars, r2_vals):
        axes[0, 0].text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
                        f'{val:.3f}', va='center', fontsize=9, color=COLORS['text'])
    axes[0, 0].grid(True, alpha=0.15, color=COLORS['grid'])
    
    # MAE
    bars = axes[0, 1].barh(names, mae_vals, color=COLORS['accent1'], alpha=0.8, edgecolor='white', linewidth=0.5)
    axes[0, 1].set_title('MAE — Mean Absolute Error (₹)', fontsize=13, fontweight='bold', color=COLORS['text'])
    for bar, val in zip(bars, mae_vals):
        axes[0, 1].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                        f'₹{val:.1f}', va='center', fontsize=9, color=COLORS['text'])
    axes[0, 1].grid(True, alpha=0.15, color=COLORS['grid'])
    
    # RMSE
    bars = axes[1, 0].barh(names, rmse_vals, color=COLORS['accent2'], alpha=0.8, edgecolor='white', linewidth=0.5)
    axes[1, 0].set_title('RMSE — Root Mean Square Error (₹)', fontsize=13, fontweight='bold', color=COLORS['text'])
    for bar, val in zip(bars, rmse_vals):
        axes[1, 0].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                        f'₹{val:.1f}', va='center', fontsize=9, color=COLORS['text'])
    axes[1, 0].grid(True, alpha=0.15, color=COLORS['grid'])
    
    # Direction Accuracy
    bar_colors = [COLORS['good'] if v > 55 else (COLORS['medium'] if v > 50 else COLORS['bad']) for v in dir_vals]
    bars = axes[1, 1].barh(names, dir_vals, color=bar_colors, alpha=0.85, edgecolor='white', linewidth=0.5)
    axes[1, 1].set_title('Direction Accuracy (%)', fontsize=13, fontweight='bold', color=COLORS['text'])
    axes[1, 1].axvline(x=50, color=COLORS['medium'], linestyle='--', alpha=0.5, label='Random (50%)')
    axes[1, 1].set_xlim(40, 70)
    for bar, val in zip(bars, dir_vals):
        axes[1, 1].text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                        f'{val:.1f}%', va='center', fontsize=9, color=COLORS['text'])
    axes[1, 1].grid(True, alpha=0.15, color=COLORS['grid'])
    
    fig.suptitle('📊 StockZen — Model Performance Summary (All Companies)',
                 fontsize=18, fontweight='bold', color=COLORS['text'], y=1.02)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor=COLORS['bg'])
    plt.close()
    print(f"\n✅ Summary chart saved: {save_path}")


def generate_realtime_accuracy_chart(realtime_results, save_path):
    """Generate a real-time accuracy results chart."""
    fig, ax = plt.subplots(figsize=(14, 8), facecolor=COLORS['bg'])
    ax.set_facecolor(COLORS['bg'])
    ax.tick_params(colors=COLORS['text'])
    for spine in ax.spines.values():
        spine.set_color(COLORS['grid'])
    
    names = [r['name'] for r in realtime_results]
    mape_vals = [r['MAPE'] for r in realtime_results]
    accuracy_vals = [100 - m for m in mape_vals]  # Accuracy = 100 - MAPE
    
    bar_colors = [COLORS['good'] if a > 95 else (COLORS['medium'] if a > 90 else COLORS['bad']) for a in accuracy_vals]
    bars = ax.barh(names, accuracy_vals, color=bar_colors, alpha=0.85, edgecolor='white', linewidth=0.5)
    
    for bar, acc, mape in zip(bars, accuracy_vals, mape_vals):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                f'{acc:.2f}% (MAPE: {mape:.2f}%)', va='center', fontsize=10, color=COLORS['text'],
                fontweight='bold')
    
    ax.set_xlim(80, 102)
    ax.axvline(x=95, color=COLORS['good'], linestyle='--', alpha=0.5, linewidth=1.5)
    ax.axvline(x=90, color=COLORS['medium'], linestyle='--', alpha=0.5, linewidth=1.5)
    ax.set_xlabel('Prediction Accuracy (%)', fontsize=12, color=COLORS['text'])
    ax.set_title('🎯 StockZen — Real-Time Prediction Accuracy (Last 30 Trading Days)',
                 fontsize=16, fontweight='bold', color=COLORS['text'], pad=15)
    ax.grid(True, alpha=0.15, color=COLORS['grid'])
    
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=COLORS['good'], label='Excellent (>95%)'),
        Patch(facecolor=COLORS['medium'], label='Good (90-95%)'),
        Patch(facecolor=COLORS['bad'], label='Needs Improvement (<90%)')
    ]
    ax.legend(handles=legend_elements, loc='lower right', fontsize=10,
              facecolor=COLORS['bg'], edgecolor=COLORS['grid'], labelcolor=COLORS['text'])
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor=COLORS['bg'])
    plt.close()
    print(f"\n✅ Real-time accuracy chart saved: {save_path}")


# ─── Real-Time Accuracy Evaluation ──────────────────────────

def evaluate_realtime_accuracy(ticker, company_name, model, scaler, eval_days=30):
    """
    Evaluate real-time accuracy by fetching recent data,
    making rolling predictions, and comparing with actual next-day prices.
    """
    print(f"\n  🔍 Evaluating real-time accuracy for {company_name}...")
    
    try:
        # Fetch enough data for features + evaluation window
        df = get_data(ticker, days=eval_days + 60)
        df_feat = prepare_features_series(df, sentiment_score=0.0)
        
        if len(df_feat) < eval_days + 1:
            eval_days = len(df_feat) - 1
        
        if eval_days < 5:
            print(f"    ⚠ Not enough data for {company_name}")
            return None
        
        # Use last eval_days rows for evaluation
        eval_df = df_feat.tail(eval_days + 1).reset_index(drop=True)
        
        actuals = []
        predictions = []
        dates = []
        
        for i in range(len(eval_df) - 1):
            row = eval_df.iloc[i:i+1]
            X = row[FEATURE_COLS].values
            X_scaled = scaler.transform(X)
            pred = model.predict(X_scaled)[0]
            
            actual_next = eval_df.iloc[i + 1]['Close']
            
            predictions.append(float(pred))
            actuals.append(float(actual_next))
            dates.append(pd.to_datetime(eval_df.iloc[i]['Date']))
        
        actuals = np.array(actuals)
        predictions = np.array(predictions)
        
        mae = mean_absolute_error(actuals, predictions)
        rmse = np.sqrt(mean_squared_error(actuals, predictions))
        r2 = r2_score(actuals, predictions)
        mape = np.mean(np.abs((actuals - predictions) / actuals)) * 100
        
        dir_actual = np.diff(actuals) > 0
        dir_pred = np.diff(predictions) > 0
        dir_acc = np.mean(dir_actual == dir_pred) * 100 if len(actuals) > 1 else 0
        
        result = {
            'ticker': ticker,
            'name': company_name,
            'MAE': round(mae, 2),
            'RMSE': round(rmse, 2),
            'R2': round(r2, 4),
            'MAPE': round(mape, 2),
            'Dir_Acc': round(dir_acc, 1),
            'eval_days': len(actuals),
            'dates': dates,
            'actuals': actuals.tolist(),
            'predictions': predictions.tolist()
        }
        
        print(f"    → Accuracy: {100 - mape:.2f}% | MAE: ₹{mae:.2f} | R²: {r2:.4f} | Dir: {dir_acc:.1f}%")
        return result
        
    except Exception as e:
        print(f"    ❌ Failed: {e}")
        return None


# ─── Main Pipeline ───────────────────────────────────────────
def main():
    print("=" * 70)
    print("  📊 StockZen — Generating Model Result Images")
    print("  Real-Time Accuracy Evaluation")
    print("=" * 70)
    
    all_training_metrics = []
    all_realtime_results = []
    
    for ticker, info in COMPANIES.items():
        name = info['name']
        clean = ticker.split('.')[0].lower()
        
        print(f"\n{'─'*50}")
        print(f"  🏢 {name} ({ticker})")
        print(f"{'─'*50}")
        
        # Load model
        model_path = os.path.join(MODEL_DIR, f'{clean}_model.pkl')
        scaler_path = os.path.join(MODEL_DIR, f'{clean}_scaler.pkl')
        metrics_path = os.path.join(MODEL_DIR, f'{clean}_metrics.json')
        
        if not os.path.exists(model_path):
            print(f"  ⚠ No model found for {name}, skipping...")
            continue
        
        model = joblib.load(model_path)
        scaler = joblib.load(scaler_path)
        
        # Load training metrics
        with open(metrics_path, 'r') as f:
            train_metrics = json.load(f)
        
        all_training_metrics.append({
            'ticker': ticker,
            'name': name.split(' ')[0] if len(name) > 15 else name,  # Shorten for chart
            'R2': train_metrics.get('R2', 0),
            'MAE': train_metrics.get('MAE', 0),
            'RMSE': train_metrics.get('RMSE', 0),
            'Dir_Acc': train_metrics.get('Direction_Accuracy_%', 50)
        })
        
        # ─ Real-time accuracy evaluation ─
        rt_result = evaluate_realtime_accuracy(ticker, name, model, scaler, eval_days=30)
        
        if rt_result:
            all_realtime_results.append(rt_result)
            
            # Generate per-company actual vs predicted chart
            chart_path = os.path.join(RESULTS_DIR, f'{clean}_actual_vs_predicted.png')
            generate_actual_vs_predicted_chart(
                ticker, name,
                rt_result['dates'],
                rt_result['actuals'],
                rt_result['predictions'],
                rt_result,
                chart_path
            )
    
    # ─ Generate summary charts ─
    if all_training_metrics:
        summary_path = os.path.join(RESULTS_DIR, 'model_performance_summary.png')
        generate_summary_chart(all_training_metrics, summary_path)
    
    if all_realtime_results:
        rt_path = os.path.join(RESULTS_DIR, 'realtime_accuracy_summary.png')
        generate_realtime_accuracy_chart(all_realtime_results, rt_path)
        
        # Save numerical results as JSON
        json_results = []
        for r in all_realtime_results:
            json_results.append({
                'ticker': r['ticker'],
                'name': r['name'],
                'accuracy_pct': round(100 - r['MAPE'], 2),
                'MAPE': r['MAPE'],
                'MAE': r['MAE'],
                'RMSE': r['RMSE'],
                'R2': r['R2'],
                'Direction_Accuracy': r['Dir_Acc'],
                'eval_days': r['eval_days']
            })
        
        json_path = os.path.join(RESULTS_DIR, 'realtime_accuracy_results.json')
        with open(json_path, 'w') as f:
            json.dump(json_results, f, indent=2)
        print(f"\n✅ Accuracy results JSON saved: {json_path}")
    
    print(f"\n{'='*70}")
    print(f"  ✅ All results saved to: {RESULTS_DIR}")
    print(f"{'='*70}")


if __name__ == '__main__':
    main()
