import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / 'results' / name).open() as f:
        return list(csv.DictReader(f))

def save(name, xlabel, ylabel, title, legend=False):
    plt.xlabel(xlabel); plt.ylabel(ylabel); plt.title(title)
    plt.grid(alpha=.25)
    if legend: plt.legend()
    plt.tight_layout(); plt.savefig(ROOT / 'plots' / (name+'.png'), dpi=300); plt.close()

(ROOT / 'plots').mkdir(exist_ok=True)
kdf=read('kdf_results.csv'); par=read('parallel_results.csv'); mpi=read('mpi_results.csv')
for alg in ('PBKDF2','scrypt'):
    rows=sorted((r for r in kdf if r['algorithm']==alg),key=lambda r:int(r['cost_parameter']))
    plt.figure(figsize=(7,4)); plt.plot([int(r['cost_parameter']) for r in rows],[1000*float(r['median_seconds']) for r in rows],'o-')
    save(alg.lower()+'_cost','Iterations' if alg=='PBKDF2' else 'Cost parameter N','Median latency (ms)',alg+' latency')
sizes=sorted({int(r['size']) for r in par}); labels=[f'2^{n.bit_length()-1}' for n in sizes]
def group(n,mode): return [r for r in par if int(r['size'])==n and r['implementation']==mode]
def best(n,mode,key='median_seconds'): return min(group(n,mode),key=lambda r:float(r[key]))
for metric,scale,ylabel,name in [('median_seconds',1000,'Median time (ms)','parallel_time'),('throughput',1,'Elements per second','parallel_throughput')]:
    plt.figure(figsize=(7,4))
    for mode in ('Sequential','OpenMP','CUDA'):
        plt.plot(labels,[float(best(n,mode)[metric])*scale for n in sizes],'o-',label=mode+(' (kernel)' if mode=='CUDA' else ''))
    plt.yscale('log'); save(name,'Input size',ylabel,'Best configuration per implementation',True)
for metric in ('speedup','efficiency'):
    plt.figure(figsize=(7,4))
    for n,label in zip(sizes,labels):
        rows=sorted(group(n,'Sequential')+group(n,'OpenMP'),key=lambda r:int(r['threads']))
        plt.plot([int(r['threads']) for r in rows],[float(r[metric]) for r in rows],'o-',label=label)
    plt.xticks([1,2,4,8,16]); save('openmp_'+metric,'CPU threads',metric.capitalize(),'OpenMP '+metric,True)
plt.figure(figsize=(7,4))
for n,label in zip(sizes,labels):
    rows=sorted(group(n,'CUDA'),key=lambda r:int(r['threads']))
    plt.plot([int(r['threads']) for r in rows],[1000*float(r['median_seconds']) for r in rows],'o-',label=label)
plt.xticks([64,128,256,512]); plt.yscale('log'); save('cuda_blocks','Threads per block','Kernel time (ms)','CUDA block-size comparison',True)
plt.figure(figsize=(7,4))
for mode,key,label in [('Sequential','median_seconds','Sequential'),('OpenMP','median_seconds','Best OpenMP'),('CUDA','median_seconds','Best CUDA kernel'),('CUDA','end_to_end_seconds','Best CUDA with transfers')]:
    plt.plot(labels,[1000*float(best(n,mode,key)[key]) for n in sizes],'o-',label=label)
plt.yscale('log'); save('cuda_transfers','Input size','Median time (ms)','Computation and transfer costs',True)
mpi.sort(key=lambda r:int(r['processes'])); p=[int(r['processes']) for r in mpi]; t=[float(r['median_seconds']) for r in mpi]; s=[t[0]/v for v in t]
for name,y,label in [('mpi_time',t,'Median time (s)'),('mpi_speedup',s,'Speedup'),('mpi_efficiency',[v/k for v,k in zip(s,p)],'Efficiency')]:
    plt.figure(figsize=(7,4)); plt.plot(p,y,'o-'); plt.xticks(p); save(name,'MPI processes',label,'MPI independent numerical tasks')
print('Generated 11 graphs in plots/.')
