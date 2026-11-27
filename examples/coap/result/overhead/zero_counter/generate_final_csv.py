import csv
import os
import numpy as np
import scipy.stats as stats

# ==========================================
# 1. CONFIGURATION
# ==========================================
SCENARIO_NAME = "zero_counter"  # Update this if you change scenarios
NODE_COUNTS = [20, 40, 60, 80, 100]

FINAL_OUTPUT_CSV = f"{SCENARIO_NAME}_overhead_final.csv"

# ==========================================
# 2. MATH FUNCTION FOR MEAN & CI (97%)
# ==========================================
def calc_mean_ci(data_list):
    """List of runs se Average aur 97% Confidence Interval calculate karta hai"""
    n = len(data_list)
    mean_val = np.mean(data_list)
    
    # Agar 1 se zyada run hain tabhi CI niklega
    if n > 1:
        # Standard Error of Mean (SD / sqrt(n))
        se = stats.sem(data_list) 
        # t-value for 97% confidence (two-tailed) based on runs (n)
        t_val = stats.t.ppf(0.985, n - 1) 
        ci = t_val * se
    else:
        # Agar sirf 1 run hai to CI calculation possible nahi hai
        return round(mean_val, 3), np.nan
        
    return round(mean_val, 3), round(ci, 3)

# ==========================================
# 3. CALCULATION LOGIC
# ==========================================
def calculate_averages():
    print(f"Calculating final averages and 97% CI for Scenario: {SCENARIO_NAME}...\n")
    
    final_data = []
    
    # Process each intermediate file automatically
    for nodes in NODE_COUNTS:
        filename = f"{nodes}_nodes_overhead.csv"
        
        if not os.path.exists(filename):
            print(f"  [!] Missing file: {filename}. Skipping...")
            continue
            
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            # Variables for all overhead columns
            dis_tx_vals, dis_rx_vals, total_dis_vals = [], [], []
            dio_tx_vals, dio_rx_vals, total_dio_vals = [], [], []
            dao_tx_vals, dao_rx_vals, total_dao_vals = [], [], []
            daoack_tx_vals, daoack_rx_vals, total_daoack_vals = [], [], []
            cc_req_tx_vals, cc_req_rx_vals, total_cc_req_vals = [], [], []
            cc_resp_tx_vals, cc_resp_rx_vals, total_cc_resp_vals = [], [], []
            avg_oh_vals, total_oh_vals = [], []
            
            valid_nodes_vals = []
            attacker_ids = set()
            victim_ids = set()
            
            run_count = 0
            
            # Har run ka data array (list) mein add ho raha hai
            for row in reader:
                dis_tx_vals.append(float(row["DIS_tx"]))
                dis_rx_vals.append(float(row["DIS_rx"]))
                total_dis_vals.append(float(row["Total_DIS"]))
                
                dio_tx_vals.append(float(row["DIO_tx"]))
                dio_rx_vals.append(float(row["DIO_rx"]))
                total_dio_vals.append(float(row["Total_DIO"]))
                
                dao_tx_vals.append(float(row["DAO_tx"]))
                dao_rx_vals.append(float(row["DAO_rx"]))
                total_dao_vals.append(float(row["Total_DAO"]))
                
                daoack_tx_vals.append(float(row["DAOACK_tx"]))
                daoack_rx_vals.append(float(row["DAOACK_rx"]))
                total_daoack_vals.append(float(row["Total_DAOACK"]))
                
                cc_req_tx_vals.append(float(row["CC_REQ_tx"]))
                cc_req_rx_vals.append(float(row["CC_REQ_rx"]))
                total_cc_req_vals.append(float(row["Total_CC_REQ"]))
                
                cc_resp_tx_vals.append(float(row["CC_RESP_tx"]))
                cc_resp_rx_vals.append(float(row["CC_RESP_rx"]))
                total_cc_resp_vals.append(float(row["Total_CC_RESP"]))
                
                avg_oh_vals.append(float(row["Avg_Overhead_Per_Node"]))
                total_oh_vals.append(float(row["Total_Network_Overhead"]))
                
                # Metadata track kar rahe hain
                valid_nodes_vals.append(float(row["Valid_Nodes"]))
                if row["Attacker_ID"] != "NA":
                    attacker_ids.add(row["Attacker_ID"])
                if row["Victim_ID"] != "NA":
                    victim_ids.add(row["Victim_ID"])

                run_count += 1
                
            if run_count > 0:
                # Har list par Average aur CI calculate ho raha hai
                avg_dis_tx, ci_dis_tx = calc_mean_ci(dis_tx_vals)
                avg_dis_rx, ci_dis_rx = calc_mean_ci(dis_rx_vals)
                avg_tot_dis, ci_tot_dis = calc_mean_ci(total_dis_vals)
                
                avg_dio_tx, ci_dio_tx = calc_mean_ci(dio_tx_vals)
                avg_dio_rx, ci_dio_rx = calc_mean_ci(dio_rx_vals)
                avg_tot_dio, ci_tot_dio = calc_mean_ci(total_dio_vals)
                
                avg_dao_tx, ci_dao_tx = calc_mean_ci(dao_tx_vals)
                avg_dao_rx, ci_dao_rx = calc_mean_ci(dao_rx_vals)
                avg_tot_dao, ci_tot_dao = calc_mean_ci(total_dao_vals)
                
                avg_daoack_tx, ci_daoack_tx = calc_mean_ci(daoack_tx_vals)
                avg_daoack_rx, ci_daoack_rx = calc_mean_ci(daoack_rx_vals)
                avg_tot_daoack, ci_tot_daoack = calc_mean_ci(total_daoack_vals)
                
                avg_cc_req_tx, ci_cc_req_tx = calc_mean_ci(cc_req_tx_vals)
                avg_cc_req_rx, ci_cc_req_rx = calc_mean_ci(cc_req_rx_vals)
                avg_tot_cc_req, ci_tot_cc_req = calc_mean_ci(total_cc_req_vals)
                
                avg_cc_resp_tx, ci_cc_resp_tx = calc_mean_ci(cc_resp_tx_vals)
                avg_cc_resp_rx, ci_cc_resp_rx = calc_mean_ci(cc_resp_rx_vals)
                avg_tot_cc_resp, ci_tot_cc_resp = calc_mean_ci(total_cc_resp_vals)
                
                avg_oh, ci_oh = calc_mean_ci(avg_oh_vals)
                avg_tot_oh, ci_tot_oh = calc_mean_ci(total_oh_vals)
                
                avg_valid_nodes = round(np.mean(valid_nodes_vals), 1)
                atk_str = " | ".join(sorted(list(attacker_ids))) if attacker_ids else "NA"
                vic_str = " | ".join(sorted(list(victim_ids))) if victim_ids else "NA"

                # Final data store karna (Mean ke just baad uski CI value)
                final_data.append([
                    nodes, run_count, avg_valid_nodes, atk_str, vic_str,
                    avg_dis_tx, ci_dis_tx, avg_dis_rx, ci_dis_rx, avg_tot_dis, ci_tot_dis,
                    avg_dio_tx, ci_dio_tx, avg_dio_rx, ci_dio_rx, avg_tot_dio, ci_tot_dio,
                    avg_dao_tx, ci_dao_tx, avg_dao_rx, ci_dao_rx, avg_tot_dao, ci_tot_dao,
                    avg_daoack_tx, ci_daoack_tx, avg_daoack_rx, ci_daoack_rx, avg_tot_daoack, ci_tot_daoack,
                    avg_cc_req_tx, ci_cc_req_tx, avg_cc_req_rx, ci_cc_req_rx, avg_tot_cc_req, ci_tot_cc_req,
                    avg_cc_resp_tx, ci_cc_resp_tx, avg_cc_resp_rx, ci_cc_resp_rx, avg_tot_cc_resp, ci_tot_cc_resp,
                    avg_oh, ci_oh, avg_tot_oh, ci_tot_oh
                ])
                print(f"  -> {nodes} Nodes: Averaged {run_count} runs successfully with CI.")

    # ==========================================
    # 4. WRITE FINAL OUTPUT
    # ==========================================
    with open(FINAL_OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # CSV Header mein nayi CI columns add kar di hain
        writer.writerow([
            "Nodes_Configured", "Valid_Runs_Averaged", "Avg_Valid_Nodes", "Attacker_IDs", "Victim_IDs",
            "Overall_Avg_DIS_tx", "CI_DIS_tx", "Overall_Avg_DIS_rx", "CI_DIS_rx", "Overall_Total_DIS", "CI_Total_DIS",
            "Overall_Avg_DIO_tx", "CI_DIO_tx", "Overall_Avg_DIO_rx", "CI_DIO_rx", "Overall_Total_DIO", "CI_Total_DIO",
            "Overall_Avg_DAO_tx", "CI_DAO_tx", "Overall_Avg_DAO_rx", "CI_DAO_rx", "Overall_Total_DAO", "CI_Total_DAO",
            "Overall_Avg_DAOACK_tx", "CI_DAOACK_tx", "Overall_Avg_DAOACK_rx", "CI_DAOACK_rx", "Overall_Total_DAOACK", "CI_Total_DAOACK",
            "Overall_Avg_CC_REQ_tx", "CI_CC_REQ_tx", "Overall_Avg_CC_REQ_rx", "CI_CC_REQ_rx", "Overall_Total_CC_REQ", "CI_Total_CC_REQ",
            "Overall_Avg_CC_RESP_tx", "CI_CC_RESP_tx", "Overall_Avg_CC_RESP_rx", "CI_CC_RESP_rx", "Overall_Total_CC_RESP", "CI_Total_CC_RESP",
            "Overall_Avg_Overhead_Per_Node", "CI_Overhead_Per_Node", "Overall_Total_Network_Overhead", "CI_Total_Network_Overhead"
        ])
        for row in final_data:
            # Handle NaN values properly for clean CSV output
            cleaned_row = [val if not (isinstance(val, float) and np.isnan(val)) else "NaN" for val in row]
            writer.writerow(cleaned_row)
            
    print(f"\nSaved final summary with Confidence Intervals as '{FINAL_OUTPUT_CSV}'")

if __name__ == "__main__":
    calculate_averages()