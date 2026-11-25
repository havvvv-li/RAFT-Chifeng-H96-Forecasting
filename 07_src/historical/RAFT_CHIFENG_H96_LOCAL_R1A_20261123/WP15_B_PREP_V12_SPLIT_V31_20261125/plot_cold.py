from matplotlib.figure import Figure

def save_curves(path,d,arrays):
    fig=Figure(figsize=(13,8),layout='constrained')
    axes=fig.subplots(3,5)
    for i,t in enumerate(('Wind','PV','Load')):
        for j in range(5):
            z=axes[i,j]
            for k,label in [('truth','Observed'),('raw','C raw'),('night_projected','C physical')]:
                z.plot(arrays[f'C/Cold-Val/{k}'][j,:,i],label=label,lw=1)
            if i==0:z.set_title(str(d.dates[j]))
            if j==0:z.set_ylabel(t)
    axes[0,0].legend(fontsize=7)
    fig.savefig(path,format='svg')
