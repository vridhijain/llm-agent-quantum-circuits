#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int ec[32], et[32]; int nm; int EVidx[256];
int path[64][2]; long long nodes, budget;
uint64_t rs=88172645463325252ULL;
static inline uint64_t rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int dfs(uint8_t *vals,int cov,int d,int depth,int pm){
  if(++nodes>budget) return -1;
  int unc=12-__builtin_popcount(cov);
  if(unc==0) return 1;
  if(unc>d) return 0;
  int slack=d-unc;
  int order[32]; for(int i=0;i<nm;i++)order[i]=i;
  for(int i=nm-1;i>0;i--){int j=rnd()%(i+1);int t=order[i];order[i]=order[j];order[j]=t;}
  for(int pass=0;pass<2;pass++) for(int k=0;k<nm;k++){ int m=order[k];
    int c=ec[m],t=et[m];
    if(pm>=0){int pc=ec[pm],pt=et[pm]; if(pc==c&&pt==t) continue; if(pt!=c&&pt!=t&&t!=pc&&t!=pt&&m<pm) continue;}
    uint8_t nv=vals[t]^vals[c]; int e=EVidx[nv]; int nc=cov; if(e>=0) nc|=1<<e;
    int isnew=nc!=cov; if(isnew!=(pass==0)) continue;
    if(!isnew&&slack==0) continue;
    uint8_t old=vals[t]; vals[t]=nv; path[depth][0]=c;path[depth][1]=t;
    int r=dfs(vals,nc,d-1,depth+1,m); vals[t]=old;
    if(r) return r;
  }
  return 0;
}
int main(int argc,char**argv){
  int CUBE[12][2]={{0,1},{1,2},{2,3},{3,0},{4,5},{5,6},{6,7},{7,4},{0,4},{1,5},{2,6},{3,7}};
  for(int i=0;i<256;i++)EVidx[i]=-1;
  for(int i=0;i<12;i++)EVidx[(1<<CUBE[i][0])|(1<<CUBE[i][1])]=i;
  char*s=argv[1]; nm=0;
  while(*s){int a,b,k; sscanf(s,"%d-%d%n",&a,&b,&k); s+=k; ec[nm]=a;et[nm]=b;nm++; ec[nm]=b;et[nm]=a;nm++; if(*s==',')s++;}
  int D=atoi(argv[2]); budget=atoll(argv[3]); int restarts=atoi(argv[4]); rs+=atoi(argv[5]);
  int found=0;
  for(int r=0;r<restarts;r++){
    int lab[8]; for(int i=0;i<8;i++)lab[i]=i;
    for(int i=7;i>0;i--){int j=rnd()%(i+1);int t=lab[i];lab[i]=lab[j];lab[j]=t;}
    uint8_t vals[8]; for(int w=0;w<8;w++)vals[w]=1<<lab[w];
    nodes=0;
    if(dfs(vals,0,D,0,-1)==1){
      printf("D %d LAB",D); for(int w=0;w<8;w++)printf(" %d",lab[w]); printf(" PATH");
      for(int i=0;i<D;i++)printf(" %d>%d",path[i][0],path[i][1]); printf("\n"); fflush(stdout);
      if(++found>=3) break;
    }
  }
}
