"""Create the charts included in the repository's review pack."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .peer_analysis import load_funds, calculate_peer_stats, ROOT


def main():
    groups=calculate_peer_stats(load_funds())
    labels=['US Equity','Global Equity','Core Bond']
    mean_exp=[groups[label]['average_expense_ratio_pct']*100 for label in labels]
    median_exp=[groups[label]['median_expense_ratio_pct']*100 for label in labels]
    fig,ax=plt.subplots(figsize=(10.5,5.6))
    x=list(range(3)); offset=0.18
    ax.bar([z-offset for z in x],mean_exp,width=0.34,label='Peer mean')
    ax.bar([z+offset for z in x],median_exp,width=0.34,label='Peer median')
    ax.set_xticks(x,labels)
    ax.set_ylabel('Annual expense ratio (%)')
    ax.set_title('Fund peer expense comparison')
    ax.grid(axis='y',alpha=0.2)
    ax.set_axisbelow(True)
    ax.legend(frameon=False)
    for i,number in enumerate(mean_exp):ax.annotate(f'{number:.2f}%',(i-offset,number),xytext=(0,5),textcoords='offset points',ha='center',fontsize=9)
    for i,number in enumerate(median_exp):ax.annotate(f'{number:.2f}%',(i+offset,number),xytext=(0,5),textcoords='offset points',ha='center',fontsize=9)
    fig.tight_layout()
    fig.savefig(ROOT/'reports'/'peer_expense_comparison.png',dpi=180)
    plt.close(fig)

    funds=load_funds()
    fig,ax=plt.subplots(figsize=(10.5,5.6))
    for g in labels:
        v=[f for f in funds if f['peer_group']==g]
        xs=[f['reported_expense_ratio_pct']*100 for f in v]
        ys=[(f['return_1y_pct']-f['benchmark_1y_pct'])*100 if f['benchmark_1y_pct'] is not None else float('nan') for f in v]
        ax.scatter(xs,ys,label=g,s=66,alpha=0.86)
    ax.axhline(0,linewidth=1,linestyle='--',alpha=0.45)
    ax.set_xlabel('Annual expense ratio (%)')
    ax.set_ylabel('1Y benchmark-relative return (percentage points)')
    ax.set_title('Expense ratio vs benchmark-relative performance')
    ax.grid(alpha=0.2)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(ROOT/'reports'/'fee_vs_return.png',dpi=180)
    plt.close(fig)
    print('Charts updated')

if __name__=='__main__':main()
