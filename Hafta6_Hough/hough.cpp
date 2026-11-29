#include <opencv2/opencv.hpp>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <chrono>
#include <cmath>
#include "line_core.hpp"
using namespace cv;
using namespace std;
const double PI=acos(-1.0);
string out="sonuclar/";
void save(string n,const Mat& m){if(!imwrite(out+n+".png",m))throw runtime_error("Kayit hatasi");}
Mat edges(const Mat& im){Mat g,e;cvtColor(im,g,COLOR_BGR2GRAY);Canny(g,e,60,140);return e;}
Mat heat(const Mat& a){Mat f,u,c;a.convertTo(f,CV_32F);log(f+1,f);normalize(f,u,0,255,NORM_MINMAX,CV_8U);applyColorMap(u,c,COLORMAP_TURBO);return c;}
vector<Point> points(const Mat& e){vector<Point> p;findNonZero(e,p);return p;}
struct LineResult{Mat a;vector<Vec2i> peaks;int D;};
LineResult lineVote(const Mat& e,int threshold){
 int D=(int)ceil(hypot(e.cols,e.rows));
 Mat a=Mat::zeros(2*D+1,180,CV_32S);
 double c[180],s[180];
 for(int t=0;t<180;t++){c[t]=cos(t*PI/180);s[t]=sin(t*PI/180);}
 // Her kenar noktasi, her theta icin bir rho hucresine oy verir.
 for(Point p:points(e))for(int t=0;t<180;t++){
  int rho=(int)floor(p.x*c[t]+p.y*s[t]+0.5);
  a.at<int>(rho+D,t)++;
 }
 vector<Vec2i> peaks;Mat work=a.clone();
 for(int k=0;k<30;k++){
  double v;Point q;minMaxLoc(work,nullptr,&v,nullptr,&q);
  if(v<threshold)break;
  peaks.push_back(Vec2i(q.y-D,q.x));
  // Parametre uzayinda yakin tepe bastirma; theta siniri rho isaretiyle sarilir.
  for(int dt=-4;dt<=4;dt++)for(int dr=-6;dr<=6;dr++){
   int t=q.x+dt,r=q.y-D+dr;
   if(t<0){t+=180;r=-r;}if(t>=180){t-=180;r=-r;}
   if(abs(r)<=D)work.at<int>(r+D,t)=0;
  }
 }
 return {a,peaks,D};
}
void drawLine(Mat& im,double r,double t,Scalar color){
 double c=cos(t),s=sin(t);Point2d p(r*c,r*s);
 line(im,p+Point2d(-1000*s,1000*c),p-Point2d(-1000*s,1000*c),color,1,LINE_AA);
}
struct CircleResult{vector<int> a;vector<Vec3i> found;int w,h,r0,r1;};
size_t idx(int x,int y,int r,int w,int h,int r0){return (size_t)(r-r0)*w*h+y*w+x;}
CircleResult circleVote(const Mat& e,int r0,int r1,int threshold,bool concentric,const Mat& source=Mat()){
 int w=e.cols,h=e.rows;vector<int>a((size_t)w*h*(r1-r0+1),0);
 vector<Point> p=points(e);double c[180],s[180];
 for(int t=0;t<180;t++){c[t]=cos(t*2*PI/180);s[t]=sin(t*2*PI/180);}
 vector<int> joint(w*h,0);
 ofstream trace;
 if(concentric){trace.open(out+"05_oylama_ornegi.csv");
  trace<<"p_x,p_y,q_x,q_y,merkez_x,merkez_y,r,hucre_oyu,merkez_destegi\n";}
 int traceCount=0;
 if(!concentric){
  for(Point q:p)for(int r=r0;r<=r1;r++)for(int t=0;t<180;t++){
   int x=(int)floor(q.x-r*c[t]+0.5),y=(int)floor(q.y-r*s[t]+0.5);
   if(x>=0&&x<w&&y>=0&&y<h)a[idx(x,y,r,w,h,r0)]++;
  }
 }else{
  // Antipodal cift oylamasi: merkez, iki kenar noktasinin orta noktasidir.
  // Sin/cos tablosu, ciftin r icin cap uclarina uyumunu test eder.
  // Ortak merkez destegi oylama SIRASINDA biriktirilir, cember listesi gruplanmaz.
  Mat gray,gx,gy;cvtColor(source,gray,COLOR_BGR2GRAY);
  Sobel(gray,gx,CV_64F,1,0);Sobel(gray,gy,CV_64F,0,1);
  for(size_t i=0;i<p.size();i++)for(size_t j=i+1;j<p.size();j++){
   Point2d d=Point2d(p[j])-Point2d(p[i]);double len=norm(d);
   int r=(int)floor(len/2+0.5);if(r<r0||r>r1)continue;
   Point2d ni(gx.at<double>(p[i]),gy.at<double>(p[i]));
   Point2d nj(gx.at<double>(p[j]),gy.at<double>(p[j]));
   if(abs(ni.dot(d))<0.998*norm(ni)*len ||
      abs(nj.dot(d))<0.998*norm(nj)*len ||norm(ni)<1||norm(nj)<1)continue;
   double angle=atan2(d.y,d.x);if(angle<0)angle+=2*PI;
   int t=(int)floor(angle*180/(2*PI)+0.5)%180;
   if(norm(d-Point2d(2*r*c[t],2*r*s[t]))>2.5)continue;
   int x=(p[i].x+p[j].x+1)/2,y=(p[i].y+p[j].y+1)/2;
   int &v=a[idx(x,y,r,w,h,r0)];v++;
   if(v==threshold)joint[y*w+x]++; // Farkli yaricap destegi, oylama icinde.
   if(traceCount<100){trace<<p[i].x<<","<<p[i].y<<","<<p[j].x<<","<<p[j].y
    <<","<<x<<","<<y<<","<<r<<","<<v<<","<<joint[y*w+x]<<"\n";traceCount++;}
  }
 }
 vector<Vec3i> found;
 if(!concentric){
  vector<int> work=a;
  for(int k=0;k<12;k++){
   auto it=max_element(work.begin(),work.end());if(*it<threshold)break;
   size_t n=it-work.begin();int x=n%w,y=(n/w)%h,r=n/(w*h)+r0;
   found.push_back(Vec3i(x,y,r));
   for(int rr=max(r0,r-5);rr<=min(r1,r+5);rr++)
    for(int yy=max(0,y-7);yy<=min(h-1,y+7);yy++)
     for(int xx=max(0,x-7);xx<=min(w-1,x+7);xx++)work[idx(xx,yy,rr,w,h,r0)]=0;
  }
 }else{
  // Bir merkezde en az iki AYRI yaricap tepesi gereklidir.
  // Merkez adaylari dogrudan joint oylama uzayindan alinir.
  vector<int> work=joint;
  for(int k=0;k<8;k++){
   auto it=max_element(work.begin(),work.end());if(*it<2)break;
   int n=(int)(it-work.begin()),x=n%w,y=n/w;
   vector<pair<int,int>> radii;
   for(int r=r0;r<=r1;r++)if(a[idx(x,y,r,w,h,r0)]>=threshold)
    radii.push_back({a[idx(x,y,r,w,h,r0)],r});
   sort(radii.rbegin(),radii.rend());vector<int> selected;
   for(auto v:radii){bool near=false;for(int r:selected)if(abs(r-v.second)<7)near=true;
    if(!near)selected.push_back(v.second);}
   if(selected.size()>=2)for(int r:selected)found.push_back(Vec3i(x,y,r));
   for(int yy=max(0,y-10);yy<=min(h-1,y+10);yy++)
    for(int xx=max(0,x-10);xx<=min(w-1,x+10);xx++)work[yy*w+xx]=0;
  }
  Mat j(h,w,CV_32S,joint.data());save("05_ortak_merkez_oylari",heat(j));
 }
 return {move(a),found,w,h,r0,r1};
}
void circleOutput(string n,const Mat& im,const CircleResult& cr){
 Mat vis=im.clone(),projection=Mat::zeros(cr.h,cr.w,CV_32S);
 for(auto v:cr.found){circle(vis,Point(v[0],v[1]),v[2],Scalar(0,0,255),1,LINE_AA);
  circle(vis,Point(v[0],v[1]),2,Scalar(0,255,0),-1);}
 for(int r=cr.r0;r<=cr.r1;r++)for(int y=0;y<cr.h;y++)for(int x=0;x<cr.w;x++)
  projection.at<int>(y,x)=max(projection.at<int>(y,x),cr.a[idx(x,y,r,cr.w,cr.h,cr.r0)]);
 save(n,vis);save(n+"_oy_max",heat(projection));
 ofstream raw(out+n+"_oylar.bin",ios::binary);raw.write((char*)cr.a.data(),cr.a.size()*sizeof(int));
}
void exportLineInput(const string& prefix,const Mat& im,const Mat& e){
 imwrite(out+prefix+"orijinal.ppm",im);
 ofstream f(out+prefix+"kenar.bin",ios::binary);
 int w=e.cols,h=e.rows;f.write((char*)&w,4);f.write((char*)&h,4);
 for(int y=0;y<h;y++)f.write((char*)e.ptr(y),w);
}
void photoTests(ostream& log){
 Mat building=imread("girdiler/building.jpg"),candies=imread("girdiler/smarties.png");
 if(building.empty()||candies.empty())throw runtime_error("Fotograf girdileri eksik");
 resize(building,building,Size(),0.5,0.5,INTER_AREA);
 save("foto_bina_girdi",building);
 Mat e=edges(building),m;medianBlur(e,m,3);
 save("foto_bina_canny",e);save("foto_bina_median",m);
 exportLineInput("foto_",building,e);
 vector<Vec2f> standard;vector<Vec4i> segments;
 HoughLines(m,standard,1,PI/180,90);
 HoughLinesP(m,segments,1,PI/180,45,50,10);
 Mat a=building.clone(),b=building.clone();
 for(auto q:standard)drawLine(a,q[0],q[1],Scalar(0,0,255));
 for(auto q:segments)line(b,{q[0],q[1]},{q[2],q[3]},Scalar(255,0,0),1,LINE_AA);
 save("foto_HoughLines",a);save("foto_HoughLinesP",b);
 auto custom=lineVote(e,150);a=building.clone();
 for(auto q:custom.peaks)drawLine(a,q[0],q[1]*PI/180,Scalar(0,0,255));
 save("foto_kendi_dogrular",a);save("foto_dogru_oylar",heat(custom.a));
 ofstream raw(out+"foto_oylar.bin",ios::binary);
 raw.write((char*)custom.a.data,custom.a.total()*4);
 log<<"Fotograf bina: "<<building.cols<<"x"<<building.rows<<", Canny="<<countNonZero(e)
 <<", median="<<countNonZero(m)<<", HoughLines="<<standard.size()
 <<", HoughLinesP="<<segments.size()<<", kendi="<<custom.peaks.size()<<"\n";
 save("foto_seker_girdi",candies);e=edges(candies);medianBlur(e,m,3);
 save("foto_seker_canny",e);save("foto_seker_median",m);
 vector<Vec3f> found;HoughCircles(m,found,HOUGH_GRADIENT,1,35,100,12,15,35);
 a=candies.clone();for(auto q:found)
  circle(a,Point(cvRound(q[0]),cvRound(q[1])),cvRound(q[2]),Scalar(0,0,255),1,LINE_AA);
 save("foto_HoughCircles",a);
 auto cr=circleVote(e,15,35,60,false);circleOutput("foto_kendi_cemberler",candies,cr);
 log<<"Fotograf seker: Canny="<<countNonZero(e)<<", median="<<countNonZero(m)
 <<", HoughCircles="<<found.size()<<", kendi="<<cr.found.size()<<"\n";
}
int main(int argc,char**argv){try{
 filesystem::create_directories(out);
 Mat l(240,320,CV_8UC3,Scalar(245,245,245));
 line(l,{25,210},{285,30},Scalar(30,30,30),5,LINE_AA);
 line(l,{30,25},{275,205},Scalar(30,30,30),5,LINE_AA);
 rectangle(l,{40,55},{260,180},Scalar(60,60,60),3,LINE_AA);
 Mat c(240,320,CV_8UC3,Scalar(245,245,245));
 circle(c,{90,110},42,Scalar(25,25,25),3,LINE_AA);
 circle(c,{230,130},57,Scalar(25,25,25),3,LINE_AA);
 Mat con(220,220,CV_8UC3,Scalar(245,245,245));
 for(int r:{28,52,78})circle(con,{110,110},r,Scalar(25,25,25),2,LINE_AA);
 if(argc>1){l=imread(argv[1]);if(l.empty())throw runtime_error("Girdi okunamadi");}
 save("00_dogrular_girdi",l);save("00_cemberler_girdi",c);save("00_esmerkez_girdi",con);
 imwrite(out+"orijinal.ppm",l);
 Mat e=edges(l),m;medianBlur(e,m,3);save("01_canny",e);save("01_median",m);
 vector<Vec2f> hl;vector<Vec4i> hp;
 HoughLines(m,hl,1,PI/180,35);HoughLinesP(m,hp,1,PI/180,20,25,12);
 Mat v=l.clone(),vp=l.clone();for(auto q:hl)drawLine(v,q[0],q[1],Scalar(0,0,255));
 for(auto q:hp)line(vp,{q[0],q[1]},{q[2],q[3]},Scalar(255,0,0),1,LINE_AA);
 save("01_HoughLines",v);save("01_HoughLinesP",vp);
 auto t=chrono::steady_clock::now();auto lr=lineVote(e,75);
 double ms=chrono::duration<double,milli>(chrono::steady_clock::now()-t).count();
 v=l.clone();for(auto q:lr.peaks)drawLine(v,q[0],q[1]*PI/180,Scalar(0,0,255));
 save("02_kendi_dogrular",v);save("02_oylama",heat(lr.a));
 ofstream raw(out+"02_oylar.bin",ios::binary);raw.write((char*)lr.a.data,lr.a.total()*4);raw.close();
 ofstream ef(out+"kenar.bin",ios::binary);int w=e.cols,h=e.rows;ef.write((char*)&w,4);ef.write((char*)&h,4);ef.write((char*)e.data,e.total());ef.close();
 Mat ce=edges(c),cm;medianBlur(ce,cm,3);save("03_canny",ce);save("03_median",cm);
 vector<Vec3f> hc;HoughCircles(cm,hc,HOUGH_GRADIENT,1,60,100,12,20,70);
 v=c.clone();for(auto q:hc)circle(v,Point(cvRound(q[0]),cvRound(q[1])),cvRound(q[2]),Scalar(0,0,255),1,LINE_AA);
 save("03_HoughCircles",v);
 auto cr=circleVote(ce,20,70,65,false);circleOutput("04_kendi_cemberler",c,cr);
 Mat ee=edges(con);save("05_canny",ee);
 auto cc=circleVote(ee,20,85,25,true,con);circleOutput("05_esmerkez",con,cc);
 ofstream log(out+"test.txt");
 log<<"OpenCV: "<<CV_VERSION<<"\nBoyut: "<<w<<"x"<<h<<"\nCanny kenar: "<<countNonZero(e)
 <<"\nMedian kenar: "<<countNonZero(m)<<"\nHoughLines: "<<hl.size()<<"\nHoughLinesP: "<<hp.size()
 <<"\nKendi dogru: "<<lr.peaks.size()<<"\nCPU dogru oylama ve tepe ms: "<<ms
 <<"\nCember Canny: "<<countNonZero(ce)<<"\nCember median: "<<countNonZero(cm)
 <<"\nHoughCircles: "<<hc.size()<<"\nKendi cember: "<<cr.found.size()<<"\nEsmerkez cember: "<<cc.found.size()<<"\n";
 for(auto q:cr.found)log<<"Cember "<<q<<"\n";
 for(auto q:cc.found)log<<"Esmerkez "<<q<<"\n";
 // Analitik dogru testi: y=30, theta=90 icin tam 80 oy.
 Mat test=Mat::zeros(80,80,CV_8U);test.row(30).setTo(255);auto check=lineVote(test,50);
 if(check.a.at<int>(30+check.D,90)!=80)throw runtime_error("Dogru testi basarisiz");
 Mat empty=Mat::zeros(40,40,CV_8U);if(!lineVote(empty,1).peaks.empty())throw runtime_error("Bos test");
 log<<"Analitik yatay dogru: 80/80; bos girdi: basarili\n";
 for(Point target:vector<Point>{{90,110},{230,130}}){bool ok=false;
  for(auto q:cr.found)if(norm(Point(q[0],q[1])-target)<=3)ok=true;
  if(!ok)throw runtime_error("Cember merkez testi basarisiz");}
 if(cc.found.size()!=3)throw runtime_error("Esmerkez adet testi basarisiz");
 for(int r:{28,52,78}){bool ok=false;for(auto q:cc.found)
  if(norm(Point(q[0],q[1])-Point(110,110))<=2&&abs(q[2]-r)<=3)ok=true;
  if(!ok)throw runtime_error("Esmerkez geometri testi basarisiz");}
 log<<"Iki cember merkezi <=3 px; esmerkez: 3/3, merkez <=2 px, yaricap <=3 px: basarili\n";
 // Bagimsiz ortak dogru kodu ile tum oy hucrelerini karsilastir.
 double ct[180],st[180];hough::tables(ct,st);vector<uchar> ev(e.datastart,e.dataend);
 auto reference=hough::cpuVote(ev,w,h,lr.D,ct,st);
 for(size_t i=0;i<reference.size();i++)if(reference[i]!=(unsigned int)lr.a.ptr<int>()[i])
  throw runtime_error("CPU oy matrisi uyusmazligi");
 log<<"Ortak CPU referansi: tum oy hucreleri esit\n";
 // Tek halka, esmerkezli aile olarak kabul edilmemeli.
 Mat single(220,220,CV_8UC3,Scalar(245,245,245));
 circle(single,{110,110},52,Scalar(25,25,25),2,LINE_AA);
 auto negative=circleVote(edges(single),20,85,25,true,single);
 if(!negative.found.empty())throw runtime_error("Tek halka negatif testi basarisiz");
 log<<"Tek halka negatif testi: 0 esmerkez aile\n";
 Mat shifted(250,260,CV_8UC3,Scalar(245,245,245));
 for(int r:{28,52,78})circle(shifted,{135,125},r,Scalar(25,25,25),2,LINE_AA);
 auto moved=circleVote(edges(shifted),20,85,25,true,shifted);
 if(moved.found.size()!=3)throw runtime_error("Kaydirilmis merkez testi");
 for(auto q:moved.found)if(norm(Point(q[0],q[1])-Point(135,125))>2)
  throw runtime_error("Kaydirilmis merkez hatasi");
 log<<"Kaydirilmis merkez (135,125): 3/3, merkez toleransi 2 px\n";
 auto separate=circleVote(ce,20,70,25,true,c);
 if(!separate.found.empty())throw runtime_error("Ayri merkez negatif testi");
 log<<"Farkli merkezli iki halka: 0 esmerkez aile\n";
 Mat families(220,430,CV_8UC3,Scalar(245,245,245));
 for(int x:{105,325})for(int r:{28,52,78})
  circle(families,{x,110},r,Scalar(25,25,25),2,LINE_AA);
 auto two=circleVote(edges(families),20,85,25,true,families);
 if(two.found.size()!=6)throw runtime_error("Iki aile testi basarisiz");
 for(auto q:two.found)if(min(norm(Point(q[0],q[1])-Point(105,110)),
  norm(Point(q[0],q[1])-Point(325,110)))>2)throw runtime_error("Iki aile merkez hatasi");
 circleOutput("05_iki_aile",families,two);
 log<<"Iki esmerkez aile: 6/6 cember, merkezler (105,110), (325,110)\n";
 // Negatif testler oy gorselini degistirdiginden asil deneyi tekrar kaydet.
 cc=circleVote(ee,20,85,25,true,con);
 // Bir kenar pikselinin verdigi oylari ayrintili dosyaya yaz.
 Point q=points(e).front();ofstream lt(out+"02_oylama_ornegi.csv");
 lt<<"x,y,theta,cos,sin,rho,son_hucre_oyu\n";
 for(int t=0;t<180;t++){int r=(int)floor(q.x*ct[t]+q.y*st[t]+0.5);
  lt<<q.x<<","<<q.y<<","<<t<<","<<ct[t]<<","<<st[t]<<","<<r
    <<","<<lr.a.at<int>(r+lr.D,t)<<"\n";}
 q=points(ce).front();ofstream cv(out+"04_oylama_ornegi.csv");
 cv<<"x,y,r,phi,a,b,son_hucre_oyu\n";
 for(int t=0;t<180;t++){
  int r=42;double ang=t*2*PI/180;
  int x=(int)floor(q.x-r*cos(ang)+0.5),y=(int)floor(q.y-r*sin(ang)+0.5);
  if(x>=0&&x<ce.cols&&y>=0&&y<ce.rows)
   cv<<q.x<<","<<q.y<<","<<r<<","<<t*2<<","<<x<<","<<y
     <<","<<cr.a[idx(x,y,r,ce.cols,ce.rows,20)]<<"\n";
 }
 photoTests(log);
 cout<<"Sonuclar kaydedildi\n";
}catch(const exception& ex){cerr<<ex.what();return 1;} }
