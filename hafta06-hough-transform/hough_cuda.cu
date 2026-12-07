// nvcc -O2 --fmad=false -std=c++17 -arch=sm_75 hough_cuda.cu -o hough_cuda
// ./hough_cuda sonuclar/kenar.bin sonuclar/orijinal.ppm 75 gpu_sentetik
#include <cuda_runtime.h>
#include "line_core.hpp"
#include <iostream>
#include <chrono>
using namespace std;
#define CK(x) do{cudaError_t status_=(x);if(status_!=cudaSuccess)throw runtime_error(cudaGetErrorString(status_));}while(0)
__constant__ double ct[180],st[180];
__global__ void vote(const unsigned char* edge,int w,int h,int D,unsigned int* a){
 size_t n=(size_t)blockIdx.x*blockDim.x+threadIdx.x;
 size_t total=(size_t)w*h*180;
 for(;n<total;n+=(size_t)blockDim.x*gridDim.x){
  int t=n%180;size_t p=n/180;if(!edge[p])continue;
  int x=p%w,y=p/w;
  int rho=(int)floor(x*ct[t]+y*st[t]+0.5);
  atomicAdd(a+(size_t)(rho+D)*180+t,1u);
 }
}
vector<unsigned int> test(const vector<unsigned char>& e,int w,int h,
 const char* name,int threshold){
 int D=(int)ceil(hypot(w,h));size_t bins=(size_t)(2*D+1)*180;
 double c[180],s[180];hough::tables(c,s);
 auto begin=chrono::steady_clock::now();
 auto ref=hough::cpuVote(e,w,h,D,c,s);
 double cpu=chrono::duration<double,milli>(chrono::steady_clock::now()-begin).count();
 vector<unsigned int> got(bins);
 unsigned char* de=nullptr;unsigned int* da=nullptr;
 CK(cudaMalloc((void**)&de,e.size()));CK(cudaMalloc((void**)&da,bins*4));
 CK(cudaMemcpy(de,e.data(),e.size(),cudaMemcpyHostToDevice));
 CK(cudaMemcpyToSymbol(ct,c,sizeof(c)));CK(cudaMemcpyToSymbol(st,s,sizeof(s)));
 int blocks=(int)min((size_t)65535,(e.size()*180+255)/256);
 CK(cudaMemset(da,0,bins*4));vote<<<blocks,256>>>(de,w,h,D,da);
 CK(cudaGetLastError());CK(cudaDeviceSynchronize());
 cudaEvent_t a,b;CK(cudaEventCreate(&a));CK(cudaEventCreate(&b));
 CK(cudaEventRecord(a));
 for(int k=0;k<10;k++){
  CK(cudaMemset(da,0,bins*4));vote<<<blocks,256>>>(de,w,h,D,da);
  CK(cudaGetLastError());
 }
 CK(cudaEventRecord(b));CK(cudaEventSynchronize(b));float gpu;
 CK(cudaEventElapsedTime(&gpu,a,b));gpu/=10;
 CK(cudaMemcpy(got.data(),da,bins*4,cudaMemcpyDeviceToHost));
 size_t mismatch=0;unsigned long long sum=0;
 for(size_t i=0;i<bins;i++){mismatch+=got[i]!=ref[i];sum+=got[i];}
 size_t count=count_if(e.begin(),e.end(),[](unsigned char v){return v!=0;});
 auto pr=hough::peaks(ref,D,threshold),pg=hough::peaks(got,D,threshold);
 bool same=pr.size()==pg.size();
 if(same)for(size_t i=0;i<pr.size();i++)
  if(pr[i].rho!=pg[i].rho||pr[i].theta!=pg[i].theta||pr[i].votes!=pg[i].votes)same=false;
 cout<<name<<": farkli_hucre="<<mismatch<<", toplam_oy="<<sum
     <<", beklenen_oy="<<count*180<<", dogru="<<pg.size()
     <<", tepe_esit="<<same<<", CPU_ms="<<cpu
     <<", GPU_sifirlama_kernel_ms="<<gpu<<"\n";
 CK(cudaFree(de));CK(cudaFree(da));CK(cudaEventDestroy(a));CK(cudaEventDestroy(b));
 if(mismatch||sum!=count*180||!same)throw runtime_error("CPU/GPU testi basarisiz");
 return got;
}
void saveResult(const vector<unsigned int>& got,int w,int h,int threshold,
 const string& original,const string& prefix){
 int D=(int)ceil(hypot(w,h));auto peaks=hough::peaks(got,D,threshold);
 auto rgb=hough::readPPM(original,w,h);hough::overlay(rgb,w,h,peaks);
 hough::writePPM(prefix+"_dogrular.ppm",rgb,w,h);
 hough::writePeaks(prefix+"_dogrular.csv",peaks);
 ofstream raw(prefix+"_oylar.bin",ios::binary);
 raw.write((char*)got.data(),got.size()*4);
 ofstream pgm(prefix+"_oylar.pgm",ios::binary);pgm<<"P5\n180 "<<2*D+1<<"\n255\n";
 double maxlog=log(1.0+*max_element(got.begin(),got.end()));
 for(unsigned int v:got){unsigned char b=maxlog>0?(unsigned char)(255*log(1.0+v)/maxlog):0;
  pgm.write((char*)&b,1);}
 if(!raw||!pgm)throw runtime_error("Sonuc dosyasi yazilamadi");
 cout<<"Cizim: "<<prefix<<"_dogrular.ppm; oylar ve dogru parametreleri kaydedildi\n";
}
int main(int argc,char** argv){try{
 int devices=0;CK(cudaGetDeviceCount(&devices));if(devices<1)throw runtime_error("CUDA GPU yok");
 cudaDeviceProp p;CK(cudaGetDeviceProperties(&p,0));cout<<"GPU: "<<p.name<<"\n";
 if(argc!=5)throw runtime_error("Kullanim: hough_cuda kenar.bin orijinal.ppm esik cikti_oneki");
 ifstream f(argv[1],ios::binary);int w=0,h=0;f.read((char*)&w,4);f.read((char*)&h,4);
 if(!f||w<1||h<1||w>4096||h>4096)throw runtime_error("Girdi boyutu gecersiz");
 vector<unsigned char> e((size_t)w*h);f.read((char*)e.data(),e.size());
 if(!f)throw runtime_error("Eksik kenar dosyasi");
 int threshold=stoi(argv[3]);if(threshold<1)throw runtime_error("Esik pozitif olmali");
 auto got=test(e,w,h,"Goruntu",threshold);
 saveResult(got,w,h,threshold,argv[2],argv[4]);
 vector<unsigned char> small(80*80,0);test(small,80,80,"Bos",50);
 for(int x=0;x<80;x++)small[30*80+x]=255;
 auto horizontal=test(small,80,80,"Yatay",50);
 int D=(int)ceil(hypot(80,80));
 if(horizontal[(30+D)*180+90]!=80)throw runtime_error("Analitik oy hatasi");
 for(int y=0;y<80;y++)small[y*80+20]=255;
 test(small,80,80,"Kesisen",50);
 for(int i=0;i<80*80;i++)small[i]=((i*37+13)%101)<7?255:0;
 test(small,80,80,"Seyrek",15);
 cout<<"SONUC: TUM CUDA TESTLERI GECTI\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}}
