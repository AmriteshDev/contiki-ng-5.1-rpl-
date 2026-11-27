import re
import csv
import os
from collections import defaultdict

# ==========================================
# 1. CONFIGURATION
# ==========================================
SCENARIO_NAME = "zero_counter"
ALL_NODE_COUNTS = [20, 40, 60, 80, 100]
TOTAL_RUNS = 10
BASE_LOG_DIR = "../../logs/zero_counter"

# ==========================================
# 2. REGEX PATTERNS
# ==========================================
NODE_INIT_PAT = re.compile(r'ID:(\d+).*?\[INFO: Main\s*\] Starting Contiki')
ATTACKER_PAT  = re.compile(r'ID:(\d+).*?\[INFO: COMPROMISE NODE\]')
VICTIM_PAT    = re.compile(r'Victim Node \(Decimal Node ID:\s*(\d+)\)')

# Control Overhead Pattern
OVERHEAD_PAT  = re.compile(
    r'\[CTRL_OVERHEAD\] node=(\d+) \| '
    r'DIS\(tx=(\d+),rx=(\d+)\) \| '
    r'DIO\(tx=(\d+),rx=(\d+)\) \| '
    r'DAO\(tx=(\d+),rx=(\d+)\) \| '
    r'DAOACK\(tx=(\d+),rx=(\d+)\) \| '
    r'CC_REQ\(tx=(\d+),rx=(\d+)\) \| '
    r'CC_RESP\(tx=(\d+),rx=(\d+)\)'
)

# ==========================================
# 3. LOG PARSER & COMPUTER
# ==========================================
def parse_and_compute_overhead(filename):
    if not os.path.exists(filename):
        return None

    # Har packet type ka tx aur rx alag track karenge
    nodes_data = defaultdict(lambda: {
        'DIS_tx': 0, 'DIS_rx': 0,
        'DIO_tx': 0, 'DIO_rx': 0,
        'DAO_tx': 0, 'DAO_rx': 0,
        'DAOACK_tx': 0, 'DAOACK_rx': 0,
        'CC_REQ_tx': 0, 'CC_REQ_rx': 0,
        'CC_RESP_tx': 0, 'CC_RESP_rx': 0,
        'total_overhead': 0
    })
    
    attacker_ids = set()
    victim_ids = set()  
    all_node_ids = set()

    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            m = NODE_INIT_PAT.search(line)
            if m:
                all_node_ids.add(int(m.group(1)))
                continue

            m = ATTACKER_PAT.search(line)
            if m:
                attacker_ids.add(int(m.group(1)))
                continue

            m = VICTIM_PAT.search(line)
            if m:
                victim_ids.add(int(m.group(1))) 
                continue

            # OVERHEAD line 
            m = OVERHEAD_PAT.search(line)
            if m:
                node_id = int(m.group(1))
                
                # Cumulative max values for tx and rx individually
                nodes_data[node_id]['DIS_tx'] = max(nodes_data[node_id]['DIS_tx'], int(m.group(2)))
                nodes_data[node_id]['DIS_rx'] = max(nodes_data[node_id]['DIS_rx'], int(m.group(3)))
                
                nodes_data[node_id]['DIO_tx'] = max(nodes_data[node_id]['DIO_tx'], int(m.group(4)))
                nodes_data[node_id]['DIO_rx'] = max(nodes_data[node_id]['DIO_rx'], int(m.group(5)))
                
                nodes_data[node_id]['DAO_tx'] = max(nodes_data[node_id]['DAO_tx'], int(m.group(6)))
                nodes_data[node_id]['DAO_rx'] = max(nodes_data[node_id]['DAO_rx'], int(m.group(7)))
                
                nodes_data[node_id]['DAOACK_tx'] = max(nodes_data[node_id]['DAOACK_tx'], int(m.group(8)))
                nodes_data[node_id]['DAOACK_rx'] = max(nodes_data[node_id]['DAOACK_rx'], int(m.group(9)))
                
                nodes_data[node_id]['CC_REQ_tx'] = max(nodes_data[node_id]['CC_REQ_tx'], int(m.group(10)))
                nodes_data[node_id]['CC_REQ_rx'] = max(nodes_data[node_id]['CC_REQ_rx'], int(m.group(11)))
                
                nodes_data[node_id]['CC_RESP_tx'] = max(nodes_data[node_id]['CC_RESP_tx'], int(m.group(12)))
                nodes_data[node_id]['CC_RESP_rx'] = max(nodes_data[node_id]['CC_RESP_rx'], int(m.group(13)))
                
               
                nodes_data[node_id]['total_overhead'] = (
                    nodes_data[node_id]['DIS_tx'] + nodes_data[node_id]['DIS_rx'] +
                    nodes_data[node_id]['DIO_tx'] + nodes_data[node_id]['DIO_rx'] +
                    nodes_data[node_id]['DAO_tx'] + nodes_data[node_id]['DAO_rx'] +
                    nodes_data[node_id]['DAOACK_tx'] + nodes_data[node_id]['DAOACK_rx'] +
                    nodes_data[node_id]['CC_REQ_tx'] + nodes_data[node_id]['CC_REQ_rx'] +
                    nodes_data[node_id]['CC_RESP_tx'] + nodes_data[node_id]['CC_RESP_rx']
                )
                continue

    total_nodes_in_log = len(all_node_ids)
    valid_node_ids = all_node_ids - attacker_ids
    valid_nodes_count = len(valid_node_ids)

    if valid_nodes_count == 0:
        return None 

    # Aggregation Variables
    totals = {
        'DIS_tx': 0, 'DIS_rx': 0,
        'DIO_tx': 0, 'DIO_rx': 0,
        'DAO_tx': 0, 'DAO_rx': 0,
        'DAOACK_tx': 0, 'DAOACK_rx': 0,
        'CC_REQ_tx': 0, 'CC_REQ_rx': 0,
        'CC_RESP_tx': 0, 'CC_RESP_rx': 0,
        'total_network_overhead': 0
    }
    
    # Valid nodes ka total calculate karenge
    for nid, d in nodes_data.items():
        if nid in valid_node_ids:
            for key in totals.keys():
                if key == 'total_network_overhead':
                    totals[key] += d['total_overhead']
                else:
                    totals[key] += d[key]

    avg_node_overhead = totals['total_network_overhead'] / valid_nodes_count if valid_nodes_count > 0 else 0.0

    atk_str = ";".join(str(a) for a in sorted(attacker_ids)) if attacker_ids else "NA"
    vic_str = ";".join(str(v) for v in sorted(victim_ids)) if victim_ids else "NA"

    return (
        total_nodes_in_log, valid_nodes_count, atk_str, vic_str,
        totals['DIS_tx'], totals['DIS_rx'],
        totals['DIO_tx'], totals['DIO_rx'],
        totals['DAO_tx'], totals['DAO_rx'],
        totals['DAOACK_tx'], totals['DAOACK_rx'],
        totals['CC_REQ_tx'], totals['CC_REQ_rx'],
        totals['CC_RESP_tx'], totals['CC_RESP_rx'],
        avg_node_overhead, totals['total_network_overhead']
    )

# ==========================================
# 4. CSV GENERATION
# ==========================================
def generate_intermediate_metrics_pipeline():
    print(f"=== Generating Intermediate Overhead CSVs for Scenario: {SCENARIO_NAME} ===\n")

    for NODE_COUNT in ALL_NODE_COUNTS:
        intermediate_csv = f"{NODE_COUNT}_nodes_overhead.csv"
        folder_name = f"log{NODE_COUNT}"

        log_files = {}
        for run_id in range(1, TOTAL_RUNS + 1):
            log_files[run_id] = os.path.join(BASE_LOG_DIR, folder_name, f"log{NODE_COUNT}_{run_id}.txt")

        with open(intermediate_csv, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Tx, Rx aur Total sab add kiye CSV headers me
            writer.writerow([
                "Run_Number", "Total_Nodes", "Valid_Nodes", "Attacker_ID", "Victim_ID",
                "DIS_tx", "DIS_rx", "Total_DIS", 
                "DIO_tx", "DIO_rx", "Total_DIO",
                "DAO_tx", "DAO_rx", "Total_DAO", 
                "DAOACK_tx", "DAOACK_rx", "Total_DAOACK",
                "CC_REQ_tx", "CC_REQ_rx", "Total_CC_REQ", 
                "CC_RESP_tx", "CC_RESP_rx", "Total_CC_RESP",
                "Avg_Overhead_Per_Node", "Total_Network_Overhead"
            ])

            for run_id, filename in log_files.items():
                result = parse_and_compute_overhead(filename)
                if result:
                    # Unpacking properly
                    (tot_n, val_n, atk_id, vic_id, 
                     dis_tx, dis_rx, dio_tx, dio_rx, 
                     dao_tx, dao_rx, dack_tx, dack_rx, 
                     creq_tx, creq_rx, cresp_tx, cresp_rx, 
                     avg_oh, tot_oh) = result
                    
                    writer.writerow([
                        run_id, tot_n, val_n, atk_id, vic_id,
                        dis_tx, dis_rx, dis_tx + dis_rx,
                        dio_tx, dio_rx, dio_tx + dio_rx,
                        dao_tx, dao_rx, dao_tx + dao_rx,
                        dack_tx, dack_rx, dack_tx + dack_rx,
                        creq_tx, creq_rx, creq_tx + creq_rx,
                        cresp_tx, cresp_rx, cresp_tx + cresp_rx,
                        round(avg_oh, 3), tot_oh
                    ])
                    print(f"  -> {filename} parsed successfully.")
                else:
                    print(f"  -> [!] No data for {filename}.")
        
        print(f"Saved Intermediate: '{intermediate_csv}'\n")

if __name__ == "__main__":
    generate_intermediate_metrics_pipeline()