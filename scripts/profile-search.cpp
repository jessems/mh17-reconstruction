// Coarse search. Sector areas approximate intersection. Final scores use polygon clipping.
#include <cmath>
#include <algorithm>
#include <vector>
using namespace std;
constexpr int K=48;
extern "C" void search_profiles(int rows,int groups,const int *offset,const float *bank,const float *area,
 const float *obs,const float *oa,float *score,short *choice){
 #pragma omp parallel for num_threads(2)
 for(int i=0;i<rows;i++){
  auto o=obs+3*K*i;
  for(int g=0;g<groups;g++){
   auto out=score+(i*groups+g)*4;
   auto sel=choice+(i*groups+g)*4;
   fill(out,out+4,-1.f);
   for(int j=offset[g];j<offset[g+1];j++){
    auto p=bank+K*j;
    float a=0,b=0,c=0;
    #pragma omp simd reduction(+:a,b,c)
    for(int k=0;k<K;k++){
     a+=min(p[k],o[k]); b+=min(p[k],o[k+K]);c+=min(p[k],o[k+2*K]);
    }
    a/=area[j]+oa[i*3]-a;b/=area[j]+oa[i*3+1]-b;c/=area[j]+oa[i*3+2]-c;
    float v[]={(b+c)*.5f,(a+c)*.5f,(a+b)*.5f,(a+b+c)/3};
    for(int m=0;m<4;m++)if(v[m]>out[m]){out[m]=v[m];sel[m]=j;}
   }
  }
 }
}
