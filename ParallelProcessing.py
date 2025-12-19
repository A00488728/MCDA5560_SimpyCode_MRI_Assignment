import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# --- DATA FOR IMPROVED (TO-BE) STATE ---
SIM_TIME = 600
EXCEL_DATA = {
    'prep': 16.8,        # IMPROVEMENT: Step 4 moved to Zone 1
    'setup': 3.96,       
    'scan': 30.0,        
    'exit_cleanup': 3.37 
}

# --- IMPROVED PARAMETERS ---
NUM_TECHS = 4            # IMPROVEMENT: 4-Tech Model (Parallel Staffing)
INTER_ARRIVAL = 40       # IMPROVEMENT: Higher throughput scheduling

# Track availability
machine_available = [0, 0] 
techs_available = [0] * NUM_TECHS  
results = []
total_pulsing = 0

for i in range(30): 
    arrival = i * (INTER_ARRIVAL / 2) 
    m_idx = i % 2      
    
    # 1. PARALLEL PREP: Any free tech can prep
    tech_idx = techs_available.index(min(techs_available))
    prep_start = max(arrival, techs_available[tech_idx])
    prep_end = prep_start + EXCEL_DATA['prep']
    techs_available[tech_idx] = prep_end 
    
    # 2. ROOM ENTRY
    mag_start = max(prep_end, machine_available[m_idx])
    
    # 3. SETUP & SCAN (Tech needed for setup)
    setup_tech_idx = techs_available.index(min(techs_available))
    setup_start = max(mag_start, techs_available[setup_tech_idx])
    scan_start = setup_start + EXCEL_DATA['setup']
    scan_end = scan_start + EXCEL_DATA['scan']
    
    # 4. CLEANUP (Tech needed again)
    cleanup_tech_idx = techs_available.index(min(techs_available))
    cleanup_start = max(scan_end, techs_available[cleanup_tech_idx])
    final_end = cleanup_start + EXCEL_DATA['exit_cleanup']
    
    machine_available[m_idx] = final_end
    techs_available[cleanup_tech_idx] = final_end
    
    if final_end <= SIM_TIME:
        total_pulsing += EXCEL_DATA['scan']
        results.append({
            'id': i+1, 'name': f"Pt {i+1}", 'arrival': arrival,
            'prep_start': prep_start, 'prep_end': prep_end,
            'mag_start': mag_start, 'scan_start': scan_start,
            'scan_end': scan_end, 'end': final_end,
            'machine': "1.5T" if m_idx == 0 else "3T"
        })

# --- CALC IMPROVED METRICS ---
actual_pts = len(results)
# NEW: Pulse Utilization calculation
pulsing_util = (total_pulsing / (SIM_TIME * 2)) * 100
idle_pct = 100 - pulsing_util

# --- CHART (TOP-TO-BOTTOM) ---
fig, ax = plt.subplots(figsize=(12, 10))
colors = {'prep': '#90EE90', 'wait': '#FF9999', 'setup': '#FFCC00', 'scan': '#4682B4', 'cleanup': '#A9A9A9'}

for p in results:
    y = p['id']
    ax.broken_barh([(p['prep_start'], p['prep_end']-p['prep_start'])], (y-0.4, 0.8), facecolors=colors['prep'])
    if p['mag_start'] > p['prep_end']:
        ax.broken_barh([(p['prep_end'], p['mag_start']-p['prep_end'])], (y-0.4, 0.8), facecolors=colors['wait'])
    ax.broken_barh([(p['mag_start'], p['scan_start']-p['mag_start'])], (y-0.4, 0.8), facecolors=colors['setup'])
    ax.broken_barh([(p['scan_start'], p['scan_end']-p['scan_start'])], (y-0.4, 0.8), facecolors=colors['scan'])
    ax.broken_barh([(p['scan_end'], p['end']-p['scan_end'])], (y-0.4, 0.8), facecolors=colors['cleanup'])

ax.invert_yaxis()

legend_patches = [mpatches.Patch(color=colors[k], label=v) for k,v in 
                  [('prep', 'Parallel Prep'), ('wait', 'Gap (Idle)'), ('setup', 'Setup'), ('scan', 'Pulsing (Scan)'), ('cleanup', 'Cleanup')]]
ax.legend(handles=legend_patches, loc='upper right', bbox_to_anchor=(1.2, 1.0))

ax.set_yticks([p['id'] for p in results])
ax.set_yticklabels([f"{p['name']} ({p['machine']})" for p in results])
ax.set_xlabel('Shift Time (Minutes)')

# UPDATED: Title now includes both Pulsing Utilization and Idle Time
ax.set_title(f"Improved State (Parallel Model) with {NUM_TECHS} Technicians\n"
             f"Pulsing Utilization: {pulsing_util:.1f}% | Total Idle Time: {idle_pct:.1f}%")

plt.tight_layout()
plt.show()

print(f"Total Patients: {actual_pts}")
print(f"Pulsing Utilization: {pulsing_util:.2f}%")
print(f"Total Idle Time: {idle_pct:.2f}%")