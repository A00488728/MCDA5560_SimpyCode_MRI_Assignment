import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# --- DATA FROM EXCEL ---
SIM_TIME = 600
EXCEL_DATA = {
    'prep': 10,      # Mean for Zone 2 prep
    'setup': 3.96,     # Mean for Step 13
    'scan': 30.0,      # Mean for Step 14
    'exit_cleanup': 3.37 # Combined Means for Step 15 & 17
}

# --- SIMULATION ---
machine_available = [0, 0] # 1.5T, 3T
tech_available = [0, 0]    # 1 Tech per machine
results = []
total_pulsing = 0

for i in range(24): # 12 slots per machine
    arrival = i * 22.5 # 45-min slots alternating
    m_idx = i % 2      # Alternates between magnets
    
    # 1. Tech preps the patient (Sequential)
    prep_start = max(arrival, tech_available[m_idx])
    prep_end = prep_start + EXCEL_DATA['prep']
    
    # 2. Room is ready for entry
    mag_start = max(prep_end, machine_available[m_idx])
    
    # 3. Room occupancy phases
    setup_end = mag_start + EXCEL_DATA['setup']
    scan_end = setup_end + EXCEL_DATA['scan']
    final_end = scan_end + EXCEL_DATA['exit_cleanup']
    
    # Tech and Machine are released at the end of cleanup
    machine_available[m_idx] = final_end
    tech_available[m_idx] = final_end
    
    if final_end <= SIM_TIME:
        total_pulsing += EXCEL_DATA['scan']
        results.append({
            'id': i+1, 'name': f"Pt {i+1}", 'arrival': arrival,
            'prep_start': prep_start, 'prep_end': prep_end,
            'mag_start': mag_start, 'scan_start': setup_end,
            'scan_end': scan_end, 'end': final_end,
            'machine': "1.5T" if m_idx == 0 else "3T"
        })

# --- CALC METRICS ---
actual_pts = len(results)
idle_pct = 100 - ((actual_pts * (EXCEL_DATA['setup'] + EXCEL_DATA['scan'] + EXCEL_DATA['exit_cleanup'])) / (SIM_TIME * 2) * 100)

print(f"Total Patients: {actual_pts}")
print(f"Pulsing Utilization: {(total_pulsing/(SIM_TIME*2))*100:.2f}%")
print(f"Total Idle Time: {idle_pct:.2f}%")

# --- CHART ---
fig, ax = plt.subplots(figsize=(12, 8))
colors = {'prep': '#90EE90', 'wait': '#FF9999', 'setup': '#FFCC00', 'scan': '#4682B4', 'cleanup': '#A9A9A9'}

for p in results:
    y = actual_pts - p['id']
    ax.broken_barh([(p['prep_start'], p['prep_end']-p['prep_start'])], (y-0.4, 0.8), facecolors=colors['prep'])
    if p['mag_start'] > p['prep_end']:
        ax.broken_barh([(p['prep_end'], p['mag_start']-p['prep_end'])], (y-0.4, 0.8), facecolors=colors['wait'])
    ax.broken_barh([(p['mag_start'], p['scan_start']-p['mag_start'])], (y-0.4, 0.8), facecolors=colors['setup'])
    ax.broken_barh([(p['scan_start'], p['scan_end']-p['scan_start'])], (y-0.4, 0.8), facecolors=colors['scan'])
    ax.broken_barh([(p['scan_end'], p['end']-p['scan_end'])], (y-0.4, 0.8), facecolors=colors['cleanup'])

# --- LEGEND CREATION ---
# Create patches for the legend to match the colors dictionary
legend_patches = [
    mpatches.Patch(color=colors['prep'], label='Preparation (Zone 2)'),
    mpatches.Patch(color=colors['wait'], label='Wait for Magnet (Bottle-neck)'),
    mpatches.Patch(color=colors['setup'], label='Room Setup'),
    mpatches.Patch(color=colors['scan'], label='Scanning (Pulsing)'),
    mpatches.Patch(color=colors['cleanup'], label='Exit & Cleanup')
]

# Add the legend to the plot
ax.legend(handles=legend_patches, loc='upper right', title="MRI Workflow Stages")

ax.set_yticks(range(actual_pts))
ax.set_yticklabels([f"{p['name']} ({p['machine']})" for p in reversed(results)])
ax.set_xlabel('Time (Minutes)')
ax.set_title(f"Current As-is Scenerio: {idle_pct:.1f}% Idle Time")
plt.tight_layout()
plt.show()