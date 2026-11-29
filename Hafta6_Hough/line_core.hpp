#pragma once
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <stdexcept>
#include <string>
namespace hough {
struct Peak {int rho,theta;unsigned int votes;};
inline void tables(double* c,double* s){
 for(int t=0;t<180;t++){
  c[t]=std::cos(t*std::acos(-1.0)/180);
  s[t]=std::sin(t*std::acos(-1.0)/180);
 }
}
inline std::vector<unsigned int> cpuVote(
 const std::vector<unsigned char>& e,int w,int h,int D,
 const double* c,const double* s){
 std::vector<unsigned int> a((size_t)(2*D+1)*180,0);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)if(e[y*w+x])
  for(int t=0;t<180;t++){
   int r=(int)std::floor(x*c[t]+y*s[t]+0.5);
   a[(size_t)(r+D)*180+t]++;
  }
 return a;
}
inline std::vector<Peak> peaks(std::vector<unsigned int> a,int D,int threshold){
 std::vector<Peak> result;
 for(int k=0;k<30;k++){
  auto it=std::max_element(a.begin(),a.end());
  if(*it<(unsigned int)threshold)break;
  size_t n=it-a.begin();int r=(int)(n/180)-D,t=n%180;
  result.push_back({r,t,*it});
  for(int dr=-6;dr<=6;dr++)for(int dt=-4;dt<=4;dt++){
   int rr=r+dr,tt=t+dt;
   if(tt<0){tt+=180;rr=-rr;}if(tt>=180){tt-=180;rr=-rr;}
   if(std::abs(rr)<=D)a[(size_t)(rr+D)*180+tt]=0;
  }
 }
 return result;
}
inline std::string token(std::istream& f){
 std::string s;
 while(f>>s){if(s[0]!='#')return s;std::getline(f,s);}
 throw std::runtime_error("PPM basligi okunamadi");
}
inline std::vector<unsigned char> readPPM(const std::string& path,int w,int h){
 std::ifstream f(path,std::ios::binary);
 if(!f||token(f)!="P6")throw std::runtime_error("P6 PPM gerekli");
 int ww=std::stoi(token(f)),hh=std::stoi(token(f)),maxv=std::stoi(token(f));
 if(ww!=w||hh!=h||maxv!=255)throw std::runtime_error("PPM boyutu uyumsuz");
 char sep;f.get(sep);if(sep=='\r'&&f.peek()=='\n')f.get();
 std::vector<unsigned char> rgb((size_t)w*h*3);f.read((char*)rgb.data(),rgb.size());
 if(!f)throw std::runtime_error("Eksik PPM");return rgb;
}
inline void writePPM(const std::string& path,const std::vector<unsigned char>& rgb,int w,int h){
 std::ofstream f(path,std::ios::binary);f<<"P6\n"<<w<<" "<<h<<"\n255\n";
 f.write((const char*)rgb.data(),rgb.size());
 if(!f)throw std::runtime_error("PPM yazilamadi");
}
inline void overlay(std::vector<unsigned char>& rgb,int w,int h,const std::vector<Peak>& p){
 double c[180],s[180];tables(c,s);
 for(auto q:p)for(int y=0;y<h;y++)for(int x=0;x<w;x++)
  if(std::abs(x*c[q.theta]+y*s[q.theta]-q.rho)<=0.65){
   size_t i=((size_t)y*w+x)*3;rgb[i]=255;rgb[i+1]=0;rgb[i+2]=0;
  }
}
inline void writePeaks(const std::string& path,const std::vector<Peak>& p){
 std::ofstream f(path);f<<"rho,theta_derece,oy\n";
 for(auto q:p)f<<q.rho<<","<<q.theta<<","<<q.votes<<"\n";
}
}
