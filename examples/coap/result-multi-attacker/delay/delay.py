import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ==========================================
# CONFIGURATION
# ==========================================
CSV_FILES = {
    # Naye structure ke hisaab se paths update kiye
    "Normal":       "normal/normal_delay_pdr_final.csv",  
    "Zero Counter": "zero_counter/zero_counter_delay_pdr_final.csv",  
    "CC Request":   "cc_request/cc_request_delay_pdr_final.csv"   
}

# Nodes ki jagah attackers use honge
EXPECTED_ATTACKERS = [1, 3, 5]

OUTPUT_AVG_RTT   = "Avg_End-to-End_Delay_with_multi_attacker.jpg"
OUTPUT_TOTAL_RTT = "Total_End-to-End_Delay_with_multi_attacker.jpg"

# attack A1 = Zero Counter
# attack A2 = CC Request

plt.rcParams['font.family'] = 'Arial'
LABELS = ["Without Attack", "With Attack A1", "With Attack A2"]


# ==========================================
# DATA LOADER
# ==========================================
def load_column_with_ci(filepath, val_col, ci_col):
    data = {}
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        for _, row in df.iterrows():
            # Column name "Nodes_Configured" se "Attacker_Count" ho gaya hai
            data[int(row["Attacker_Count"])] = (float(row[val_col]), float(row[ci_col]))
    else:
        print(f"  [Warning] File not found: {filepath}")
    return data

# ==========================================
# GENERIC BAR PLOTTER WITH ERROR BARS
# ==========================================
def plot_bars(plot_data, error_data, ylabel, output_file, value_fmt="{:.1f}"):
    x       = np.arange(len(EXPECTED_ATTACKERS))
    width   = 0.25
    offsets = [-width, 0, width]

    hatches = ['//', '\\\\', 'xx']
    colors  = ['#2ca02c', '#1f77b4', '#d62728']

    fig, ax = plt.subplots(figsize=(7, 5))

    bars_list = []
    
    for i, (label, filepath) in enumerate(CSV_FILES.items()):
        bars = ax.bar(
            x + offsets[i], plot_data[label], width,
            yerr=error_data[label],
            capsize=4,
            error_kw={'elinewidth': 1.5, 'capthick': 1.5, 'ecolor': 'black'},
            label=LABELS[i],
            color='white',         
            edgecolor=colors[i],   
            hatch=hatches[i],      
            linewidth=1.5,         
            zorder=3
        )
        bars_list.append(bars)

    # X-Label update kiya
    ax.set_xlabel('Number of Attackers', fontsize=15)
    ax.set_ylabel(ylabel, fontsize=15)
    ax.set_ylim(bottom=100, top=1000)
    ax.set_xticks(x)
    ax.set_xticklabels([str(n) for n in EXPECTED_ATTACKERS])

   # X-axis and Y-axis numerical tick labels
    ax.tick_params(axis='both', labelsize=13)

    ax.ticklabel_format(style='plain', axis='y')
    # ax.legend(title="Scenarios", fontsize=10, loc='upper left')
    ax.legend( fontsize=12, loc='lower center', bbox_to_anchor=(0.5, 1), ncol=3)
    ax.grid(axis='y', linestyle='--', alpha=0.7, zorder=0)

    # for i, bars in enumerate(bars_list):
    #     scenario_key = list(CSV_FILES.keys())[i]
    #     scenario_cis = error_data[scenario_key]
        
    #     for j, bar in enumerate(bars):
    #         height = bar.get_height()
    #         current_ci = scenario_cis[j]
            
    #         if height > 0:
    #             ci_offset = 0 if np.isnan(current_ci) else current_ci
    #             text_y = height + ci_offset + (height * 0.02)
                
    #             ax.text(
    #                 bar.get_x() + bar.get_width() / 2.,
    #                 text_y,
    #                 value_fmt.format(height),
    #                 ha='center', va='bottom',
    #                 fontsize=9, rotation=45, fontweight='bold'
    #             )

    ax.margins(y=0.05)
    plt.tight_layout()
    # plt.savefig(output_file, dpi=1000)
    plt.savefig(output_file, format='jpg', dpi=1000)
    plt.close()
    print(f"  Saved: '{output_file}'")

# ==========================================
# PLOT 1 — Average RTT (ms)
# ==========================================
def plot_avg_rtt():
    print("\nPlotting Avg End-to-End Delay...")
    plot_data = {}
    error_data = {}
    
    for label, filepath in CSV_FILES.items():
        extracted = load_column_with_ci(filepath, "Overall_Avg_RTT(ms)", "CI_Avg_RTT(ms)") 
        p_data, e_data = [], []
        for n in EXPECTED_ATTACKERS:
            if n not in extracted:
                print(f"[CRITICAL] Missing {n} attackers data in {label}. Check simulation logs.")
                return
            p_data.append(extracted[n][0])
            e_data.append(extracted[n][1])
        plot_data[label] = p_data
        error_data[label] = e_data

    plot_bars(plot_data, error_data, "Average End-to-End Delay (ms)", OUTPUT_AVG_RTT)

# ==========================================
# PLOT 2 — Total RTT (ms)
# ==========================================
def plot_total_rtt():
    print("\nPlotting Total End-to-End Delay...")
    plot_data = {}
    error_data = {}
    
    for label, filepath in CSV_FILES.items():
        extracted = load_column_with_ci(filepath, "Overall_Total_RTT(ms)", "CI_Total_RTT(ms)") 
        p_data, e_data = [], []
        for n in EXPECTED_ATTACKERS:
            if n not in extracted:
                print(f"[CRITICAL] Missing {n} attackers data in {label}. Check simulation logs.")
                return
            p_data.append(extracted[n][0])
            e_data.append(extracted[n][1])
        plot_data[label] = p_data
        error_data[label] = e_data

    plot_bars(plot_data, error_data, "Total End-to-End Delay (ms)", OUTPUT_TOTAL_RTT)

if __name__ == "__main__":
    print("End-to-End Delay Graph Generator")
    plot_avg_rtt()
    plot_total_rtt()
    print("\nDone.")