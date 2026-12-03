import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import glob
import re

# ==========================================
# 1. 提取数据并重命名
# ==========================================
files = glob.glob("*_FINAL_RESULTS_MMPBSA.csv")
all_data = []

for f in files:
    sample_name = f.replace('_FINAL_RESULTS_MMPBSA.csv', '')
    # 名字替换
    if sample_name == 'jinfang100':
        sample_name = 'jinfang'
    elif sample_name == 'qilu100ns':
        sample_name = 'qilu'
        
    with open(f, 'r') as file:
        content = file.read()
    numbers = re.findall(r'-?\d+\.\d+', content)
    chunk_size = 12 if len(numbers) % 12 == 0 else 13
        
    for i in range(0, len(numbers) - chunk_size + 1, chunk_size):
        chunk = numbers[i : i + chunk_size]
        try:
            if chunk_size == 13:
                vdw_idx, eel_idx, egb_idx, esurf_idx, total_idx = 4, 5, 8, 9, 12
            else:
                vdw_idx, eel_idx, egb_idx, esurf_idx, total_idx = 3, 4, 7, 8, 11
            
            total_val = float(chunk[total_idx])
            
            # 过滤假数据
            if total_val > 0 or total_val < -150:
                continue
                
            all_data.append({
                'Sample': sample_name,
                'TOTAL': float(chunk[total_idx]),
                'VDWAALS': float(chunk[vdw_idx]),
                'EEL': float(chunk[eel_idx]),
                'EGB': float(chunk[egb_idx]),
                'ESURF': float(chunk[esurf_idx])
            })
        except:
            pass

df = pd.DataFrame(all_data)

# ==========================================
# 2. 绘图参数设置
# ==========================================
plt.rcParams['font.weight'] = 'bold'
plt.rcParams['axes.labelweight'] = 'bold'
sns.set_theme(style="ticks", font_scale=1.0)

# 8张图对应的 metrics 和 titles
metrics = ['TOTAL', 'VDWAALS', 'EEL', 'EGB', 'ESURF']
titles = [
    'Total Binding Free Energy Comparison', 
    'MM/GBSA Energy Comparison: VDWAALS', 
    'MM/GBSA Energy Comparison: EEL', 
    'MM/GBSA Energy Comparison: EGB', 
    'MM/GBSA Energy Comparison: ESURF'
]
ylabel_texts = ['ΔTOTAL (kcal/mol)', 'ΔVDWAALS (kcal/mol)', 'Delta EEL (kcal/mol)', 'Delta EGB (kcal/mol)', 'Delta ESURF (kcal/mol)']

# ==========================================
# 3. 循环生成 5 张能量项 Boxplot
# ==========================================
for metric, title, ylabel in zip(metrics, titles, ylabel_texts):
    # 按当前指标独立排序
    current_order = df.groupby('Sample')[metric].median().sort_values(ascending=True).index.tolist()
    
    df_temp = df.copy()
    df_temp['Sample'] = pd.Categorical(df_temp['Sample'], categories=current_order, ordered=True)
    
    colors = sns.color_palette("Set2", len(current_order))
    
    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=300) 
    
    sns.boxplot(
        x='Sample', y=metric, data=df_temp, 
        palette=colors, 
        width=0.6, 
        showfliers=False, 
        linewidth=1.0, 
        boxprops=dict(alpha=0.9, edgecolor='black'),
        medianprops=dict(linewidth=1.5, color='black'), 
        ax=ax
    )
    
    sns.stripplot(
        x='Sample', y=metric, data=df_temp, 
        color='#444444', 
        size=1.2, 
        alpha=0.35, 
        jitter=0.2, 
        ax=ax
    )
    
    if df_temp[metric].max() > 0:
        ax.axhline(0, color='gray', linestyle='--', linewidth=0.8, alpha=0.6)
    
    plt.title(title, fontsize=14, pad=15)
    plt.ylabel(ylabel, fontsize=12)
    plt.xlabel('Complex Systems', fontsize=12)
    
    plt.xticks(rotation=35, ha='right', fontsize=11)
    plt.yticks(fontsize=11)
    
    sns.despine()
    
    y_min, y_max = ax.get_ylim()
    ax.set_ylim(y_min - 5, y_max + 5)
    
    plt.tight_layout()
    plt.savefig(f"Boxplot_{metric}.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"📊 已生成: Boxplot_{metric}.png")

# ==========================================
# 4. 额外生成 3 张配体-受体相互作用 Boxplot
# ==========================================
ligand_metrics = ['VDWAALS', 'EEL', 'ESURF']
ligand_titles = [
    'Ligand-Receptor Van der Waals Interaction', 
    'Ligand-Receptor Electrostatic Interaction', 
    'Ligand-Receptor Non-polar Solvation'
]
ligand_ylabels = ['ΔVDWAALS (kcal/mol)', 'ΔEEL (kcal/mol)', 'ΔESURF (kcal/mol)']

for metric, title, ylabel in zip(ligand_metrics, ligand_titles, ligand_ylabels):
    current_order = df.groupby('Sample')[metric].median().sort_values(ascending=True).index.tolist()
    
    df_temp = df.copy()
    df_temp['Sample'] = pd.Categorical(df_temp['Sample'], categories=current_order, ordered=True)
    
    colors = sns.color_palette("Set2", len(current_order))
    
    fig, ax = plt.subplots(figsize=(12, 5.5), dpi=300) 
    
    sns.boxplot(
        x='Sample', y=metric, data=df_temp, 
        palette=colors, 
        width=0.6, 
        showfliers=False, 
        linewidth=1.0, 
        boxprops=dict(alpha=0.9, edgecolor='black'),
        medianprops=dict(linewidth=1.5, color='black'), 
        ax=ax
    )
    
    sns.stripplot(
        x='Sample', y=metric, data=df_temp, 
        color='#444444', 
        size=1.2, 
        alpha=0.35, 
        jitter=0.2, 
        ax=ax
    )
    
    plt.title(title, fontsize=14, pad=15)
    plt.ylabel(ylabel, fontsize=12)
    plt.xlabel('Complex Systems', fontsize=12)
    
    plt.xticks(rotation=35, ha='right', fontsize=11)
    plt.yticks(fontsize=11)
    
    sns.despine()
    
    y_min, y_max = ax.get_ylim()
    ax.set_ylim(y_min - 5, y_max + 5)
    
    plt.tight_layout()
    plt.savefig(f"Ligand_Interaction_{metric}.png", dpi=300, bbox_inches='tight')
    plt.close()
    print(f"📊 已生成: Ligand_Interaction_{metric}.png")

print("\n🎉 全部 8 张图生成完毕！请查看当前目录下的所有 .png 文件。")
