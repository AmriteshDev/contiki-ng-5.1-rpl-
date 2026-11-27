import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ==========================================
# FILE CONFIGURATIONS
# ==========================================
CSV_FILES = {
    "Normal": "normal/generate_csv/normal_energy_final.csv",                 
    "Zero Counter": "zero_counter/generate_csv/zero_counter_energy_final.csv", 
    "CC Request": "cc_request/generate_csv/cc_request_energy_final.csv"        
}

OUTPUT_IMAGE = "Average_TX_Energy_Comparison.jpg"
EXPECTED_NODES = [20, 40, 60, 80, 100]

# attack A1 = Zero Counter
# attack A2 = CC Request

plt.rcParams['font.family'] = 'Arial'
LABELS = ["Without Attack", "With Attack A1", "With Attack A2"]

def get_total_avg_energy(filepath):
    """CSV se Nodes, Average Energy aur CI ko dictionary me extract karta hai"""
    data = {}
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        for _, row in df.iterrows():
            nodes = int(row["Nodes_Configured"])
           
            # Energy ke saath CI bhi read karna
            energy = float(row["Overall_Avg_TX(mJ)"]) 
            ci = float(row["CI_TX(mJ)"]) 

            # Tuple format mein (energy, ci) save karenge
            data[nodes] = (energy, ci)
    else:
        print(f"  [Warning] File not found: {filepath}")
    return data

def plot_graph():
    print("Reading CSV files and generating graph...")
    
    plot_data = {}
    error_data = {} 
    
    # Extract data for all scenarios
    for label, filepath in CSV_FILES.items():
        extracted = get_total_avg_energy(filepath)
        
        p_data = []
        e_data = []
        
        for n in EXPECTED_NODES:
            # STRICT CHECK: Agar kisi node ka data nahi mila, to graph plotting rok do
            if n not in extracted:
                print(f"\n[CRITICAL ERROR] '{label}' scenario mein {n} nodes ka data MISSING hai!")
                print("Missing data ko 0.0 dikhana galat hai, isliye graph generation rok diya gaya hai.")
                print("Kripya apne simulation logs check karein.")
                return  # Program yahin ruk jayega
            
            p_data.append(extracted[n][0])
            e_data.append(extracted[n][1])
            
        plot_data[label] = p_data
        error_data[label] = e_data

    # Set up the bar graph positions
    x = np.arange(len(EXPECTED_NODES))
    width = 0.26 # Teen bars ke liye 0.25 width

    fig, ax = plt.subplots(figsize=(8, 5))

    offsets = [-width, 0, width]
    hatches = ['//', '\\\\', 'xx']
    colors  = ['#2ca02c', '#1f77b4', '#d62728']

    bars_list = []
    
    # Plot bars dynamically
    for i, (label, filepath) in enumerate(CSV_FILES.items()):
        bars = ax.bar(
            x + offsets[i], plot_data[label], width,
            yerr=error_data[label],   # Error bars ki height
            capsize=4,                # Error bar ki upper aur lower line (cap) ka size
            error_kw={'elinewidth': 1.5, 'capthick': 1.5, 'ecolor': 'black'}, # Error bar styling
            label=LABELS[i],
            color='white',         
            edgecolor=colors[i],   
            hatch=hatches[i],      
            linewidth=1.5,         
            zorder=3
        )
        bars_list.append(bars)
 
    ax.set_xlabel('Number of Nodes', fontsize=15)
    ax.set_ylabel('Average TX Energy Consumption (mJ)', fontsize=15)

    ax.set_ylim(bottom=10, top=55)
    
    ax.set_xticks(x)
    ax.set_xticklabels([str(n) for n in EXPECTED_NODES])
    # X-axis and Y-axis numerical tick labels
    ax.tick_params(axis='both', labelsize=13)

    ax.ticklabel_format(style='plain', axis='y')
    # ax.legend(title="Scenarios", fontsize=10, loc='upper left')
    ax.legend( fontsize=14, loc='lower center', bbox_to_anchor=(0.5, 1), ncol=3)
    ax.grid(axis='y', linestyle='--', alpha=0.7, zorder=0)

    # Values likhne ke liye loop
    # for i, bars in enumerate(bars_list):
    #     scenario_key = list(CSV_FILES.keys())[i]
    #     scenario_cis = error_data[scenario_key]
        
    #     for j, bar in enumerate(bars):
    #         height = bar.get_height()
    #         current_ci = scenario_cis[j]
    #         if height > 0:
    #             # Agar CI 'NaN' hai (jaise single run case mein), to text position ke liye ci_offset = 0 lenge
    #             ci_offset = 0 if np.isnan(current_ci) else current_ci
                
    #             # Text ko error bar ke cap ke thoda upar rakhenge
    #             text_y = height + ci_offset + (height * 0.02)
    #             ax.text(bar.get_x() + bar.get_width()/2., text_y,
    #                     f'{height:.1f}', ha='center', va='bottom', fontsize=9, rotation=45, fontweight='bold')

    # Save Graph
    ax.margins(y=0.05)
    plt.tight_layout()
    # plt.savefig(OUTPUT_IMAGE, dpi=1000)
    plt.savefig(OUTPUT_IMAGE, format='jpg', dpi=1000)
    print(f"\nGraph successfully saved as '{OUTPUT_IMAGE}'")

if __name__ == "__main__":
    plot_graph()