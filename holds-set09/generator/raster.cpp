// Small orthographic depth rasterizer for catalog illustrations, CPU only.
#include <algorithm>
#include <cmath>
using namespace std;
extern "C" void raster(int w,int h,int n,double* pts,int* tri,float* d){
 for(int i=0;i<n;i++){
  double *a=pts+3*tri[3*i],*b=pts+3*tri[3*i+1],*c=pts+3*tri[3*i+2];
  double u=b[0]-a[0],v=b[1]-a[1],r=c[0]-a[0],s=c[1]-a[1], det=u*s-v*r;
  if(abs(det)<1e-12) continue;
  for(int j=max(0,(int)ceil(min({a[1],b[1],c[1]}))); j<=min(h-1.,max({a[1],b[1],c[1]}));j++)
   for(int k=max(0,(int)ceil(min({a[0],b[0],c[0]}))); k<=min(w-1.,max({a[0],b[0],c[0]}));k++){
    double B=((k-a[0])*s-(j-a[1])*r)/det,C=(u*(j-a[1])-v*(k-a[0]))/det;
    if(B>=-1e-6&&C>=-1e-6&&C+B<=1+1e-6) d[j*w+k]=max(d[j*w+k],float(a[2]+B*(b[2]-a[2])+C*(c[2]-a[2])));
   }
 }
}
