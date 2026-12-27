// Standalone orthographic look-dev renderer. Reads evaluated Blender meshes and transforms.
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdlib>
using namespace std;
struct V {float x,y,z;};
struct Mesh {V color; vector<V> points;vector<array<int,3>> faces;};
template<class T> void readn(T* x,size_t n=1){if(fread(x,sizeof(T),n,stdin)!=n) exit(2);}
int main(int argc,char**argv){
 if(argc!=4)return 1;
 int w=atoi(argv[1]),h=w*9/16,N=w*h;bool pip=atoi(argv[2]);int frames=atoi(argv[3]);
 int count;readn(&count);vector<Mesh> meshes(count);
 for(auto &m:meshes){
  int v,f;readn(&v);readn(&f);readn(&m.color);
  m.points.resize(v);m.faces.resize(f);readn(m.points.data(),v);readn(m.faces.data(),f);
 }
 vector<float> z(N);vector<unsigned char> buf(N*3);vector<int> id(N);vector<V> pts;
 for(int frame=0;frame<frames;frame++){
  fill(z.begin(),z.end(),-1e6f);fill(id.begin(),id.end(),-1);
  for(int j=0;j<count;j++){
   float a[12];readn(a,12);auto &m=meshes[j];V col=m.color;
   if(a[11]>-.01||a[11]<-200)continue;
   pts.resize(m.points.size());float x0=w,x1=0,y0=h,y1=0;
   for(int i=0;i<(int)pts.size();i++){
    V p=m.points[i];auto dot=[&](int k){return a[k]*p.x+a[k+1]*p.y+a[k+2]*p.z+a[k+3];};
    float x=(dot(0)+.5f)*w,y=h*.5f-dot(4)*w;
    x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y);pts[i]={x,y,dot(8)};
   }
   if(x1<=0||y1<=0||x0>=w||y0>=h||x1-x0<.4)continue;
   for(auto t:m.faces){
    V u=pts[t[0]],v=pts[t[1]],r=pts[t[2]];
    int l=max(0,int(min({u.x,v.x,r.x}))),b=min(w-1,int(max({u.x,v.x,r.x})));
    int top=max(0,int(min({u.y,v.y,r.y}))),end=min(h-1,int(max({u.y,v.y,r.y})));
    if(l>b||top>end)continue;
    float dx=v.x-u.x,dy=v.y-u.y,ex=r.x-u.x,ey=r.y-u.y,det=dx*ey-dy*ex;
    if(fabs(det)<.00001f)continue;
    float dz=v.z-u.z,ez=r.z-u.z,nx=(ey*dz-dy*ez)/det,ny=(dx*ez-ex*dz)/det;
    float k=a[0]*a[0]+a[1]*a[1]+a[2]*a[2];float unit=w*sqrt(k);
    float d=(.52f*nx*unit+.68f*ny*unit+.5f)/sqrt(1+(nx*nx+ny*ny)*unit*unit);
    float light=pip?(d>.8?1.09f:d>.25?1.f:.73f):.66f+.43f*max(0.f,d);
    if(col.x+col.y+col.z>660)light=1;
    unsigned char c[3];int ii=0;for(float x:{col.x,col.y,col.z})c[ii++]=min(255.f,x*light);
    for(int y=top;y<=end;y++){
     float Y=y+.5f-u.y;
     for(int x=l;x<=b;x++){
      float X=x+.5f-u.x,s=(X*ey-Y*ex)/det,q=(dx*Y-dy*X)/det;
      if(s<-.00001||q<-.00001||s+q>1.00001)continue;
      int i=y*w+x;float depth=u.z+X*nx+Y*ny;
      if(depth<=z[i])continue;
      z[i]=depth;id[i]=j;copy(c,c+3,&buf[i*3]);
     }
    }
   }
  }
  for(int i=0;i<N;i++){
   if(id[i]<0){buf[3*i]=24;buf[3*i+1]=37;buf[3*i+2]=69;continue;}
   if(pip&&i>w*2&&i<N-w*2&&(z[i]-z[i+2]>.075||z[i]-z[i+2*w]>.075||z[i]-z[i-2]>.075||z[i]-z[i-2*w]>.075)){
    buf[3*i]=22;buf[3*i+1]=26;buf[3*i+2]=52;
   }
  }
  if(fwrite(buf.data(),1,N*3,stdout)!=N*3)return 3;
 }
}
