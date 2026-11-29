#include <opencv2/opencv.hpp>
#include <complex>
#include <vector>
#include <random>
#include <fstream>
#include <iomanip>
#include <filesystem>
#include <iostream>
#include <algorithm>
#include <cmath>
#include <limits>
using namespace std;
using namespace cv;
using C=complex<double>;
using V=vector<double>;
using Z=vector<C>;
const double PI=acos(-1.0);
const string OUT="sonuclar/";
bool power2(size_t n){return n && !(n&(n-1));}
void require(bool ok,const string& message){if(!ok)throw runtime_error(message);}

// 1: Vektor parametre olarak alinir ve sinusten uretilen orneklerle doldurulur.
void sineFill(V& out,double phase,double amplitude,double frequency,double fs){
 require(power2(out.size()),"Vektor boyutu 2'nin kuvveti olmali");
 require(fs>0 && frequency>0 && frequency<fs/2 && amplitude>=0,"Sinus parametreleri gecersiz");
 for(size_t n=0;n<out.size();n++)out[n]=amplitude*sin(2*PI*frequency*n/fs+phase);
}
// 2: Gurultu sinyalin yari tepe-tepe genligine gore tanimlanir.
V addNoise(const V& x,double ratio,unsigned seed){
 require(!x.empty() && ratio>=0 && ratio<=1,"Gurultu orani [0,1] olmali");
 auto mm=minmax_element(x.begin(),x.end());double amplitude=(*mm.second-*mm.first)/2;
 mt19937 gen(seed);uniform_real_distribution<double> noise(-ratio*amplitude,ratio*amplitude);
 V y=x;for(double& v:y)v+=noise(gen);return y;
}
int reflect(int i,int n){
 if(n==1)return 0;
 while(i<0||i>=n){if(i<0)i=-i;if(i>=n)i=2*n-2-i;}
 return i;
}
// 3: Uclarda reflect101 sinir kosulu kullanilir.
V gaussian1D(const V& x,double sigma,int radius){
 require(!x.empty()&&sigma>0&&radius>=0,"Gauss parametreleri gecersiz");
 V kernel(2*radius+1),y(x.size());double sum=0;
 for(int j=-radius;j<=radius;j++){kernel[j+radius]=exp(-j*j/(2*sigma*sigma));sum+=kernel[j+radius];}
 for(double& k:kernel)k/=sum;
 for(int i=0;i<(int)x.size();i++)for(int j=-radius;j<=radius;j++)
  y[i]+=x[reflect(i+j,(int)x.size())]*kernel[j+radius];
 return y;
}
V median1D(const V& x,int size){
 require(!x.empty()&&size>0&&size%2==1,"Medyan boyutu pozitif tek sayi olmali");
 V y(x.size()),window(size);int radius=size/2;
 for(int i=0;i<(int)x.size();i++){
  for(int j=-radius;j<=radius;j++)window[j+radius]=x[reflect(i+j,(int)x.size())];
  nth_element(window.begin(),window.begin()+radius,window.end());y[i]=window[radius];
 }return y;
}
// 4: Hazir FFT/DFT kullanilmayan dogrudan DFT. Ters donusumde 1/N olcegi.
Z dft1(const Z& x,bool inverse=false){
 size_t N=x.size();require(power2(N),"DFT boyutu 2'nin kuvveti olmali");
 Z w(N),y(N);double sign=inverse?1:-1;
 for(size_t j=0;j<N;j++)w[j]=polar(1.0,sign*2*PI*j/N);
 for(size_t k=0;k<N;k++)for(size_t n=0;n<N;n++)y[k]+=x[n]*w[(k*n)%N];
 if(inverse)for(C& v:y)v/=double(N);
 return y;
}
Z asComplex(const V& x){return Z(x.begin(),x.end());}
V realPart(const Z& z){V v;for(C c:z)v.push_back(c.real());return v;}
// Tek tarafli genlik; DC ve Nyquist iki ile carpilmaz.
double amp(const Z& z,size_t k){
 return abs(z[k])/z.size()*((k==0||k==z.size()/2)?1:2);
}
// 6: Esik iki eslenik katsayiya ayni uygulanir, faz bilgisi korunur.
Z thresholdSpectrum(Z z,double threshold){
 require(threshold>=0,"Esik negatif olamaz");
 for(size_t k=0;k<z.size();k++)if(amp(z,k)<threshold)z[k]=0;
 return z;
}
V harmonicFilter(const V& x,double threshold){
 return realPart(dft1(thresholdSpectrum(dft1(asComplex(x)),threshold),true));
}
double mse(const V& a,const V& b){
 require(a.size()==b.size()&&!a.empty(),"Metrik boyutu gecersiz");
 double s=0;for(size_t i=0;i<a.size();i++)s+=(a[i]-b[i])*(a[i]-b[i]);return s/a.size();
}
void csv(const string& name,const vector<string>& labels,const vector<V>& columns){
 ofstream f(OUT+name+".csv");require(bool(f),"CSV acilamadi");f<<setprecision(16);
 for(size_t j=0;j<labels.size();j++)f<<(j?",":"")<<labels[j];f<<"\n";
 for(size_t i=0;i<columns[0].size();i++){
  for(size_t j=0;j<columns.size();j++)f<<(j?",":"")<<columns[j][i];f<<"\n";
 }
}
void spectrumCSV(const string& name,const vector<Z>& spectra,double fs){
 V frequency(spectra[0].size()/2+1);vector<V> columns(1,frequency);
 vector<string> labels={"Hz"};
 for(size_t k=0;k<frequency.size();k++)columns[0][k]=k*fs/spectra[0].size();
 for(size_t j=0;j<spectra.size();j++){
  V a(frequency.size());for(size_t k=0;k<a.size();k++)a[k]=amp(spectra[j],k);
  columns.push_back(a);labels.push_back("genlik"+to_string(j));
 }csv(name,labels,columns);
}
void complexCSV(const string& name,const Z& z,double fs){
 ofstream f(OUT+name+".csv");f<<setprecision(16)<<"k,Hz,re,im,genlik,faz\n";
 for(size_t k=0;k<z.size();k++)f<<k<<","<<k*fs/z.size()<<","<<z[k].real()
  <<","<<z[k].imag()<<","<<amp(z,k)<<","<<arg(z[k])<<"\n";
}

// 7: Ayrilabilir 2B DFT; once satirlar, sonra sutunlar donusturulur.
using Grid=vector<Z>;
Grid dft2(Grid a,bool inverse=false){
 require(!a.empty()&&power2(a.size())&&power2(a[0].size()),"2B boyutlar 2'nin kuvveti olmali");
 int h=(int)a.size(),w=(int)a[0].size();
 for(auto& row:a){require((int)row.size()==w,"Duzensiz matris");row=dft1(row,inverse);}
 for(int x=0;x<w;x++){
  Z column(h);for(int y=0;y<h;y++)column[y]=a[y][x];
  column=dft1(column,inverse);for(int y=0;y<h;y++)a[y][x]=column[y];
 }return a;
}
Grid toGrid(const Mat& img){
 require(img.type()==CV_64F,"Gri double goruntu gerekli");
 Grid a(img.rows,Z(img.cols));
 for(int y=0;y<img.rows;y++)for(int x=0;x<img.cols;x++)a[y][x]=img.at<double>(y,x);
 return a;
}
Grid imageDFT(const Mat& image){
 require(!image.empty()&&(image.channels()==1||image.channels()==3),"Gri veya BGR resim gerekli");
 Mat gray,real;
 if(image.channels()==3)cvtColor(image,gray,COLOR_BGR2GRAY);else gray=image;
 gray.convertTo(real,CV_64F);return dft2(toGrid(real));
}
Mat toImage(const Grid& a){
 Mat m((int)a.size(),(int)a[0].size(),CV_64F);
 for(int y=0;y<m.rows;y++)for(int x=0;x<m.cols;x++)m.at<double>(y,x)=a[y][x].real();
 return m;
}
V flat(const Mat& a){V v;for(int y=0;y<a.rows;y++)for(int x=0;x<a.cols;x++)v.push_back(a.at<double>(y,x));return v;}
void saveImage(const string& name,const Mat& a,bool signedView=false){
 Mat u;a.convertTo(u,CV_8U,1,signedView?128:0);
 require(imwrite(OUT+name+".png",u),"Goruntu kaydedilemedi");
 ofstream raw(OUT+name+".bin",ios::binary);
 for(int y=0;y<a.rows;y++)raw.write((char*)a.ptr<double>(y),a.cols*sizeof(double));
}
void saveComplex2(const string& name,const Grid& a){
 ofstream raw(OUT+name+".bin",ios::binary);
 for(auto row:a)for(C z:row){double pair[2]={z.real(),z.imag()};raw.write((char*)pair,sizeof(pair));}
}
Mat logSpectrum(const Grid& a){
 int h=(int)a.size(),w=(int)a[0].size();Mat m(h,w,CV_64F);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)
  m.at<double>((y+h/2)%h,(x+w/2)%w)=log(1+abs(a[y][x]));
 return m;
}
// 8: Girdi [0,255]. Gauss sigma'si gri seviye birimindedir.
Mat gaussianNoise(const Mat& src,double sigma,unsigned seed){
 require(sigma>=0,"Sigma negatif olamaz");Mat y=src.clone();
 require(src.type()==CV_64F&&!src.empty(),"Gri double goruntu gerekli");
 double lo,hi;minMaxLoc(src,&lo,&hi);require(lo>=0&&hi<=255,"Girdi [0,255] olmali");
 if(sigma==0)return y;
 mt19937 gen(seed);normal_distribution<double> noise(0,sigma);
 for(int r=0;r<y.rows;r++)for(int c=0;c<y.cols;c++)
  y.at<double>(r,c)=clamp(src.at<double>(r,c)+noise(gen),0.0,255.0);
 return y;
}
Mat saltPepper(const Mat& src,double ratio,unsigned seed){
 require(ratio>=0&&ratio<=1,"Salt pepper orani [0,1] olmali");Mat y=src.clone();
 require(src.type()==CV_64F&&!src.empty(),"Gri double goruntu gerekli");
 double lo,hi;minMaxLoc(src,&lo,&hi);require(lo>=0&&hi<=255,"Girdi [0,255] olmali");
 mt19937 gen(seed);uniform_real_distribution<double> u(0,1);
 for(int r=0;r<y.rows;r++)for(int c=0;c<y.cols;c++){
  double p=u(gen);if(p<ratio/2)y.at<double>(r,c)=0;
  else if(p<ratio)y.at<double>(r,c)=255;
 }return y;
}
// 9: Metrikler, kirpilmamis double cikti ile temiz referans arasinda hesaplanir.
struct Metrics{double mse,mae,rmse,psnr,zncc,mean;};
Metrics metrics(const Mat& original,const Mat& result){
 V a=flat(original),b=flat(result);double am=0,bm=0;
 for(size_t i=0;i<a.size();i++){am+=a[i];bm+=b[i];}am/=a.size();bm/=b.size();
 double ab=0,aa=0,bb=0,mae=0;
 for(size_t i=0;i<a.size();i++){
  ab+=(a[i]-am)*(b[i]-bm);aa+=pow(a[i]-am,2);bb+=pow(b[i]-bm,2);mae+=abs(a[i]-b[i]);
 }double e=mse(a,b);
 return {e,mae/a.size(),sqrt(e),e<1e-20?numeric_limits<double>::infinity():10*log10(255*255/e),
  aa*bb>1e-20?ab/sqrt(aa*bb):numeric_limits<double>::quiet_NaN(),bm};
}
// 10: Ideal dairesel maskeler. Frekanslar goruntu basina cevrim biriminde.
double maskValue(const string& kind,double d){
 if(kind=="LP")return d<=12;
 if(kind=="HP")return d>12;
 if(kind=="BP")return d>=6&&d<=22;
 if(kind=="BR")return !(d>=6&&d<=22);
 throw runtime_error("Bilinmeyen filtre");
}
Grid filter2(Grid a,const string& kind){
 int h=(int)a.size(),w=(int)a[0].size();
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int fy=y<=h/2?y:y-h,fx=x<=w/2?x:x-w;
  a[y][x]*=maskValue(kind,hypot(fx,fy));
 }return a;
}
Grid lowPassAt(Grid a,double cutoff){
 require(cutoff>0,"Kesim pozitif olmali");int h=(int)a.size(),w=(int)a[0].size();
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int fy=y<=h/2?y:y-h,fx=x<=w/2?x:x-w;
  if(hypot(fx,fy)>cutoff)a[y][x]=0;
 }return a;
}
void tests(ostream& log){
 for(int n:{1,2,8,32}){
  Z x(n);for(int i=0;i<n;i++)x[i]=C(sin(i*.37),cos(i*.21));
  auto f=dft1(x),r=dft1(f,true);double err=0;
  Mat input(1,n,CV_64FC2);for(int i=0;i<n;i++)input.at<Vec2d>(0,i)={x[i].real(),x[i].imag()};
  Mat expected;cv::dft(input,expected);
  for(int i=0;i<n;i++){
   err=max(err,abs(r[i]-x[i]));Vec2d v=expected.at<Vec2d>(0,i);
   require(abs(f[i]-C(v[0],v[1]))<1e-10,"1B OpenCV karsilastirma");
  }require(err<1e-10,"1B ters donusum");
 }log<<"1B kompleks DFT/IDFT ve OpenCV: N=1,2,8,32 GECTI\n";
 Z impulse(16);impulse[0]=1;for(C z:dft1(impulse))require(abs(z-C(1))<1e-12,"Darbe testi");
 Z nyquist(16);for(int n=0;n<16;n++)nyquist[n]=n%2?-3:3;
 require(abs(amp(dft1(nyquist),8)-3)<1e-10,"Nyquist olceklemesi");
 Z constant(16,C(7));require(abs(amp(dft1(constant),0)-7)<1e-10,"DC olceklemesi");
 log<<"Darbe, DC ve Nyquist genlikleri: GECTI\n";
 Mat test(8,16,CV_64F);for(int y=0;y<8;y++)for(int x=0;x<16;x++)test.at<double>(y,x)=sin(x*.3)+y;
 auto f=dft2(toGrid(test));Mat expected;cv::dft(test,expected,DFT_COMPLEX_OUTPUT);
 double error=0;for(int y=0;y<8;y++)for(int x=0;x<16;x++){
  Vec2d v=expected.at<Vec2d>(y,x);error=max(error,abs(f[y][x]-C(v[0],v[1])));
 }require(error<1e-9,"2B OpenCV karsilastirma");
 require(norm(toImage(dft2(f,true)),test,NORM_INF)<1e-10,"2B ters donusum");
 log<<"2B dikdortgen 8x16 DFT: OpenCV en buyuk fark="<<error<<" GECTI\n";
 Mat valid=test+2;
 require(norm(gaussianNoise(valid,0,1),valid,NORM_INF)==0,"Gauss sifir");
 require(norm(saltPepper(valid,0,1),valid,NORM_INF)==0,"SP sifir");
 V x(128);sineFill(x,.3,12,8,128);require(addNoise(x,0,1)==x,"Sifir gurultu");
 auto y=addNoise(x,1,1);auto mm=minmax_element(x.begin(),x.end());
 for(size_t i=0;i<x.size();i++)require(abs(y[i]-x[i])<=(*mm.second-*mm.first)/2+1e-12,"Gurultu siniri");
 int caught=0;try{dft1(Z(7));}catch(...){caught++;}
 try{addNoise(x,1.1,1);}catch(...){caught++;}
 try{saltPepper(test,-.1,1);}catch(...){caught++;}
 require(caught==3,"Gecersiz girdi testleri");
 require(mse(V(9,3),gaussian1D(V(9,3),1,3))<1e-25,"Gauss sabit");
 require(median1D(V(9,3),5)==V(9,3),"Medyan sabit");
 require(isnan(metrics(Mat::ones(4,4,CV_64F),Mat::ones(4,4,CV_64F)).zncc),"Sabit ZNCC");
 for(double d:{0.,6.,12.,22.,35.}){
  require(maskValue("LP",d)+maskValue("HP",d)==1,"LP HP tumleyen");
  require(maskValue("BP",d)+maskValue("BR",d)==1,"BP BR tumleyen");
 }log<<"Gurultu sinirlari, sifir gurultu, gecersiz girdiler, sabit filtre, ZNCC ve maskeler: GECTI\n";
}
int main(){try{
 filesystem::create_directories(OUT);ofstream log(OUT+"test.txt");log<<setprecision(14);
 tests(log);const int N=1024;const double fs=1024;
 V t(N),x1(N),x2(N);for(int n=0;n<N;n++)t[n]=n/fs;
 sineFill(x1,PI/6,12,50,fs);sineFill(x2,-PI/4,5,30,fs);
 V n1=addNoise(x1,.25,101),n2=addNoise(x2,.25,202),sum(N),cleanSum(N),noise1(N),noise2(N);
 for(int n=0;n<N;n++){sum[n]=n1[n]+n2[n];cleanSum[n]=x1[n]+x2[n];noise1[n]=n1[n]-x1[n];noise2[n]=n2[n]-x2[n];}
 V gauss=gaussian1D(n1,1,3),median=median1D(n1,5),cascade=median1D(gauss,5);
 csv("sinyaller",{"t","temiz1","gurultulu1","gurultu1","gauss","medyan","gauss_medyan","temiz2","gurultulu2","gurultu2","temiz_toplam","toplam"},
  {t,x1,n1,noise1,gauss,median,cascade,x2,n2,noise2,cleanSum,sum});
 auto X1=dft1(asComplex(x1)),X2=dft1(asComplex(x2));
 auto Y1=dft1(asComplex(n1)),Y2=dft1(asComplex(n2)),S=dft1(asComplex(sum));
 require(abs(amp(X1,50)-12)<1e-10&&abs(amp(X2,30)-5)<1e-10,"Sinus genlik testi");
 double linearity=0;for(int k=0;k<N;k++)linearity=max(linearity,abs(S[k]-Y1[k]-Y2[k]));
 require(linearity<1e-8,"DFT dogrusalligi");
 spectrumCSV("spektrum1",{X1,Y1},fs);spectrumCSV("spektrum2",{X2,Y2},fs);
 spectrumCSV("spektrum_toplam",{dft1(asComplex(cleanSum)),S},fs);
 V r1=harmonicFilter(n1,2),r2=harmonicFilter(n2,2),rs=harmonicFilter(sum,2);
 complexCSV("katsayilar_temiz1",X1,fs);complexCSV("katsayilar_gurultulu1",Y1,fs);
 complexCSV("katsayilar_temiz2",X2,fs);complexCSV("katsayilar_gurultulu2",Y2,fs);
 complexCSV("katsayilar_toplam",S,fs);
 spectrumCSV("esik_spektrum",{S,thresholdSpectrum(S,2)},fs);
 csv("yeniden",{"t","temiz1","gurultulu1","esik1","temiz2","gurultulu2","esik2","temiz_toplam","gurultulu_toplam","esik_toplam"},
  {t,x1,n1,r1,x2,n2,r2,cleanSum,sum,rs});
 ofstream signalMetrics(OUT+"sinyal_metrikleri.csv");signalMetrics<<setprecision(14)<<"islem,MSE,RMSE\n";
 auto sm=[&](string name,const V& ref,const V& v){double e=mse(ref,v);signalMetrics<<name<<","<<e<<","<<sqrt(e)<<"\n";};
 sm("gurultulu1",x1,n1);sm("Gauss1",x1,gauss);sm("Medyan1",x1,median);sm("Esik1",x1,r1);
 sm("GaussMedyan1",x1,cascade);
 sm("gurultulu2",x2,n2);sm("Esik2",x2,r2);sm("gurultulu_toplam",cleanSum,sum);sm("Esik_toplam",cleanSum,rs);
 auto countBins=[&](Z z){int n=0;for(int k=0;k<=N/2;k++)if(amp(z,k)>=2)n++;return n;};
 require(countBins(Y1)==1&&countBins(Y2)==1&&countBins(S)==2,"Esik bin sayisi");
 require(mse(x1,r1)<mse(x1,n1)&&mse(x2,r2)<mse(x2,n2)&&mse(cleanSum,rs)<mse(cleanSum,sum),"Esik iyilestirme");
 double energy=0,frequencyEnergy=0;for(double v:sum)energy+=v*v;
 for(C v:S)frequencyEnergy+=norm(v)/N;
 require(abs(energy-frequencyEnergy)/energy<1e-12,"Parseval testi");
 log<<"Sinus tepe genlikleri: "<<amp(X1,50)<<" ve "<<amp(X2,30)<<" GECTI\n";
 log<<"DFT dogrusallik en buyuk hata="<<linearity<<" GECTI\n";
 log<<"Esik sonrasi pozitif frekans sayisi: 1,1,2 GECTI\n";
 log<<"Parseval bagil hatasi="<<abs(energy-frequencyEnergy)/energy<<" GECTI\n";
 Mat image=imread("girdiler/building.jpg",IMREAD_GRAYSCALE);require(!image.empty(),"Girdi resmi yok");
 resize(image,image,Size(128,128),0,0,INTER_AREA);image.convertTo(image,CV_64F);
 Mat gn=gaussianNoise(image,20,303),sp=saltPepper(image,.1,404);
 vector<pair<string,Mat>> inputs={{"temiz",image},{"gauss",gn},{"tuzbiber",sp}};
 vector<Grid> spectra;vector<Mat> logs;
 for(auto item:inputs){spectra.push_back(imageDFT(item.second));logs.push_back(logSpectrum(spectra.back()));
  saveComplex2(item.first+"_kompleks",spectra.back());}
 double globalMin=1e99,globalMax=-1e99;
 for(Mat m:logs){double a,b;minMaxLoc(m,&a,&b);globalMin=min(globalMin,a);globalMax=max(globalMax,b);}
 ofstream im(OUT+"goruntu_metrikleri.csv");im<<setprecision(14)<<"girdi,islem,MSE,MAE,RMSE,PSNR,ZNCC,ortalama\n";
 auto record=[&](string input,string operation,const Mat& result){auto m=metrics(image,result);
  im<<input<<","<<operation<<","<<m.mse<<","<<m.mae<<","<<m.rmse<<","<<m.psnr<<","<<m.zncc<<","<<m.mean<<"\n";};
 for(int i=0;i<3;i++){
  string name=inputs[i].first;Mat src=inputs[i].second;
  saveImage(name,src);Mat spec;logs[i].convertTo(spec,CV_8U,255/(globalMax-globalMin),-globalMin*255/(globalMax-globalMin));
  imwrite(OUT+name+"_spektrum.png",spec);record(name,"girdi",src);
  Grid inverseGrid=dft2(spectra[i],true);double imagMax=0;
  for(auto row:inverseGrid)for(C v:row)imagMax=max(imagMax,abs(v.imag()));
  require(imagMax<1e-9,"Ters DFT sanal artik");
  Mat inverse=toImage(inverseGrid);saveImage(name+"_ters",inverse);record(name,"IDFT",inverse);
  require(norm(inverse,src,NORM_INF)<1e-9,"Resim ters donusum");
  log<<name<<" DFT/IDFT en buyuk piksel hatasi="<<norm(inverse,src,NORM_INF)<<" GECTI\n";
  for(string type:{"LP","HP","BP","BR"}){
   Grid filtered=dft2(filter2(spectra[i],type),true);double residue=0;
   for(auto row:filtered)for(C v:row)residue=max(residue,abs(v.imag()));
   require(residue<1e-9,"Maske eslenik simetrisi");
   Mat result=toImage(filtered);
   record(name,type,result);saveImage(name+"_"+type,result,type=="HP"||type=="BP");
   bool dcKeep=type=="LP"||type=="BR";
   require(abs(mean(result)[0]-(dcKeep?mean(src)[0]:0))<1e-8,"Filtre DC testi");
  }
 }
 ofstream sweep(OUT+"kesim_deneyi.csv");sweep<<setprecision(14)<<"girdi,kesim,MSE,PSNR,ZNCC\n";
 for(int i:{1,2})for(int cutoff:{8,12,24,40,48,56,64}){
  Mat result=toImage(dft2(lowPassAt(spectra[i],cutoff),true));auto m=metrics(image,result);
  sweep<<inputs[i].first<<","<<cutoff<<","<<m.mse<<","<<m.psnr<<","<<m.zncc<<"\n";
  if((i==1&&cutoff==56)||(i==2&&cutoff==24))saveImage(inputs[i].first+"_onarim",result);
 }
 Mat reference;cv::dft(image,reference,DFT_COMPLEX_OUTPUT);double maxerr=0;
 for(int y=0;y<128;y++)for(int x=0;x<128;x++){
  Vec2d v=reference.at<Vec2d>(y,x);maxerr=max(maxerr,abs(spectra[0][y][x]-C(v[0],v[1])));
 }require(maxerr<1e-7,"128x128 OpenCV testi");
 log<<"128x128 DFT OpenCV en buyuk fark="<<maxerr<<" GECTI\n";
 int changed=countNonZero(sp!=image);log<<"Salt pepper degisen piksel="<<changed<<"/16384\n";
 log<<"DC koruma/silme: 12 filtre sonucu GECTI\nTUM TESTLER GECTI\n";
 cout<<"Sonuclar ve testler kaydedildi\n";
}catch(const exception& e){cerr<<e.what()<<"\n";return 1;}}
