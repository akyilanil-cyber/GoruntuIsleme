from pathlib import Path
import numpy as np
import csv,json
root=Path(__file__).resolve().parent
p=root/'sonuclar'
def load(name):return np.genfromtxt(p/(name+'.csv'),delimiter=',',names=True)
s=load('sinyaller');r=load('yeniden');N=len(s);fs=1024
checks={}
kernel=np.exp(-np.arange(-3,4,dtype=float)**2/2);kernel/=kernel.sum()
g=np.convolve(np.pad(s['gurultulu1'],3,mode='reflect'),kernel,mode='valid')
m=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(s['gurultulu1'],2,mode='reflect'),5),axis=1)
gm=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(g,2,mode='reflect'),5),axis=1)
assert np.max(np.abs(g-s['gauss']))<1e-12
assert np.max(np.abs(m-s['medyan']))<1e-12
assert np.max(np.abs(gm-s['gauss_medyan']))<1e-12
checks['numpy_uzaysal_filtreler']='Gauss, medyan, Gauss->medyan dogrulandi'
for name,col in [('temiz1','temiz1'),('gurultulu1','gurultulu1'),('temiz2','temiz2'),
                 ('gurultulu2','gurultulu2'),('toplam','toplam')]:
    c=load('katsayilar_'+name)
    actual=c['re']+1j*c['im'];ref=np.fft.fft(s[col])
    err=float(np.max(np.abs(actual-ref)));assert err<1e-8
    checks['numpy_1B_'+name]=err
for src,target in [('gurultulu1','esik1'),('gurultulu2','esik2'),('toplam','esik_toplam')]:
    f=np.fft.fft(s[src]);amplitude=np.abs(f)/N*2;amplitude[[0,N//2]]/=2
    f[amplitude<2]=0
    err=float(np.max(np.abs(np.fft.ifft(f).real-r[target])))
    assert err<1e-9;checks['numpy_esik_'+src]=err
for name in ['temiz','gauss','tuzbiber']:
    a=np.fromfile(p/(name+'.bin'),dtype='<f8').reshape(128,128)
    z=np.fromfile(p/(name+'_kompleks.bin'),dtype='<f8').reshape(128,128,2)
    f=z[:,:,0]+1j*z[:,:,1]
    err=float(np.max(np.abs(f-np.fft.fft2(a))));assert err<1e-7
    checks['numpy_2B_'+name]=err
    assert np.max(np.abs(np.fft.ifft2(f).real-a))<1e-9
    freq=np.fft.fftfreq(128)*128;yy,xx=np.meshgrid(freq,freq,indexing='ij');d=np.hypot(xx,yy)
    masks={'LP':d<=12,'HP':d>12,'BP':(d>=6)&(d<=22),'BR':~((d>=6)&(d<=22))}
    for mask,h in masks.items():
        actual=np.fromfile(p/(name+'_'+mask+'.bin'),dtype='<f8').reshape(128,128)
        expected=np.fft.ifft2(f*h).real
        assert np.max(np.abs(actual-expected))<1e-9
    checks['numpy_maskeler_'+name]='4/4'
original=np.fromfile(p/'temiz.bin',dtype='<f8')
for row in csv.DictReader((p/'goruntu_metrikleri.csv').open()):
    path=row['girdi']+('' if row['islem']=='girdi' else '_ters' if row['islem']=='IDFT' else '_'+row['islem'])
    b=np.fromfile(p/(path+'.bin'),dtype='<f8')
    mse=np.mean((original-b)**2);assert np.isclose(mse,float(row['MSE']),rtol=1e-10,atol=1e-20)
    a0=original-original.mean();b0=b-b.mean();z=np.dot(a0,b0)/np.sqrt(np.dot(a0,a0)*np.dot(b0,b0))
    assert abs(z-float(row['ZNCC']))<1e-10
checks['metrikler']='18/18 MSE ve ZNCC dogrulandi'
(p/'bagimsiz_kontrol.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False,indent=2))
