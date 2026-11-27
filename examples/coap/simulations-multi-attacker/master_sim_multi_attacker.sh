#!/bin/bash

# ==========================================
# 1. SETUP VARIABLES 
# ==========================================
COOJA_DIR="/home/amritesh/contiki-ng-5.1_rpl/tools/cooja"
CSC_DIR="/home/amritesh/contiki-ng-5.1_rpl/examples/coap/simulations-multi-attacker"

# Base directory for logs
BASE_LOG_DIR="/home/amritesh/contiki-ng-5.1_rpl/examples/coap/result-multi-attacker/logs"

ATTACKER_DIR="/home/amritesh/contiki-ng-5.1_rpl/examples/coap/coap-example-attacker"
SERVER_DIR="/home/amritesh/contiki-ng-5.1_rpl/examples/coap/coap-example-server" 
CLIENT_DIR="/home/amritesh/contiki-ng-5.1_rpl/examples/coap/coap-example-client" 

SCENARIOS=("normal" "cc_request" "zero_counter")
#SCENARIOS=("zero_counter")
# Attackers list
ATTACKERS=(1 3 5)
#ATTACKERS=(5)
TOTAL_RUNS=10
NODE=60

# ==========================================
# 2. PROGRESS CALCULATION SETUP
# ==========================================
NUM_SCENARIOS=${#SCENARIOS[@]}
NUM_ATTACKERS=${#ATTACKERS[@]}
TOTAL_SIMULATIONS=$((NUM_SCENARIOS * NUM_ATTACKERS * TOTAL_RUNS))
CURRENT_SIM=0

echo "STARTING MULTI-ATTACKER MASS AUTOMATION"
echo "Total Simulations to run: $TOTAL_SIMULATIONS"
echo "========================================================"

# ==========================================
# 3. AUTOMATION LOOP
# ==========================================
for s in "${SCENARIOS[@]}"
do
  # --- AUTO-CHANGE ATTACK MODE ---
  if [ "$s" == "normal" ]; then
    MODE=0
  elif [ "$s" == "zero_counter" ]; then
    MODE=1
  elif [ "$s" == "cc_request" ]; then
    MODE=2
  fi

  echo "========================================================"
  echo "  SCENARIO: $s | Setting ATTACK_MODE: $MODE"
  echo "========================================================"
  
  sed -i "s/#define ATTACK_MODE .*/#define ATTACK_MODE $MODE/" "$ATTACKER_DIR/project-conf.h"

  # Clean old builds
  cd "$ATTACKER_DIR" && make clean TARGET=cooja > /dev/null 2>&1
  cd "$SERVER_DIR" && make clean TARGET=cooja > /dev/null 2>&1
  cd "$CLIENT_DIR" && make clean TARGET=cooja > /dev/null 2>&1
  
  for a in "${ATTACKERS[@]}"
  do
    # Yahan attack folder create hoga logs ke andar
    mkdir -p "$BASE_LOG_DIR/$s/attack${a}"
    
    for r in $(seq 1 $TOTAL_RUNS)
    do
      CURRENT_SIM=$((CURRENT_SIM + 1))
      PERCENT=$((CURRENT_SIM * 100 / TOTAL_SIMULATIONS))
      
      # CHANGE 1: CSC file ab nayi directory structure (attack folder) aur run number ke hisaab se read hogi
      CSC_FILE="$CSC_DIR/$s/attack${a}/${s}_${r}.csc"
      
      # Exact log file format as requested: log60_1.txt, log60_2.txt
      LOG_FILE="$BASE_LOG_DIR/$s/attack${a}/log60_${r}.txt"
      
      echo ""
      echo "--------------------------------------------------------"
      echo "PROGRESS: [ $PERCENT% ] completed ($CURRENT_SIM out of $TOTAL_SIMULATIONS)"
      echo "RUNNING: Scenario: [$s] | Attackers: $a | Run: $r/$TOTAL_RUNS"
      echo "--------------------------------------------------------"
      
      if [ ! -f "$CSC_FILE" ]; then
          echo "Error: $CSC_FILE nahi mili! Skipping..."
          continue
      fi

      cd "$COOJA_DIR"
      rm -f COOJA.testlog
      
      # CHANGE 2: --random-seed argument hata diya gaya hai. Ab seed sirf CSC file se use hoga
      ./gradlew run --no-daemon --args="--no-gui $CSC_FILE" > console_output.txt
      
      if [ -f "COOJA.testlog" ]; then
          mv COOJA.testlog "$LOG_FILE"
          echo "✅ Saved Data to: $s/attack${a}/log60_${r}.txt"
      else
          echo "❌ Error: COOJA.testlog nahi mili!"
      fi
      
    done
  done
done

echo ""
echo "PROGRESS: [ 100% ] - ALL $TOTAL_SIMULATIONS SIMULATIONS COMPLETED!"
