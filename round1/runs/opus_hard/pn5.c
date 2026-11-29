#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
// parity network IDA*: n=8 wires
int NE; int ec[32], et[32]; int nm;
int EVidx[256];
#define HS (1<<24)
uint64_t hk[HS]; uint32_t hc[HS]; int8_t hd[HS]; uint32_t hstamp[HS]; uint32_t stamp=1;
int path[64][2];
long long nodes=0;
static inline int lookup_store(uint64_t v, uint32_t c, int d){
  uint64_t h=(v*0x9E3779B97F4A7C15ULL) ^ (c*0xC2B2AE3D27D4EB4FULL); h^=h>>29;
  uint32_t i=h&(HS-1);
  for(int p=0;p<8;p++){ uint32_t j=(i+p)&(HS-1);
    if(hstamp[j]!=stamp){hstamp[j]=stamp;hk[j]=v;hc[j]=c;hd[j]=d;return 0;}
    if(hk[j]==v&&hc[j]==c){ if(hd[j]>=d) return 1; hd[j]=d; return 0;}
  }
  hstamp[i]=stamp;hk[i]=v;hc[i]=c;hd[i]=d; return 0;
}
int dfs(uint8_t *vals, int cov, int d, int depth, int pm){
  nodes++;
  int unc=12-__builtin_popcount(cov);
  if(unc==0) return 1;
  if(unc>d) return 0;
  uint64_t key; memcpy(&key,vals,8);
  if(lookup_store(key,(uint32_t)cov|((uint32_t)(pm+1)<<12),d)) return 0;
  int slack=d-unc;
  for(int pass=0;pass<2;pass++)
  for(int m=0;m<nm;m++){
    int c=ec[m], t=et[m];
    { uint8_t nv0=vals[t]^vals[c]; int e0=EVidx[nv0]; int isnew=(e0>=0 && !((cov>>e0)&1)); if(isnew!=(pass==0)) continue; }
    if(pm>=0){int pc=ec[pm],pt=et[pm]; if(pc==c&&pt==t) continue; if(pt!=c&&pt!=t&&t!=pc&&t!=pt && m<pm) continue;}
    uint8_t nv=vals[t]^vals[c];
    int e=EVidx[nv]; int nc=cov; if(e>=0) nc|=1<<e;
    if(nc==cov && slack==0) continue;
    uint8_t old=vals[t]; vals[t]=nv;
    path[depth][0]=c; path[depth][1]=t;
    if(dfs(vals,nc,d-1,depth+1,m)){vals[t]=old; return 1;}
    vals[t]=old;
  }
  return 0;
}
int main(int argc,char**argv){
  // argv[1]: edges "a-b,a-b,..."; argv[2]: dmin; argv[3]: dmax; stdin: labelings lines of 8 ints
  int CUBE[12][2]={{0,1},{1,2},{2,3},{3,0},{4,5},{5,6},{6,7},{7,4},{0,4},{1,5},{2,6},{3,7}};
  for(int i=0;i<256;i++)EVidx[i]=-1;
  for(int i=0;i<12;i++)EVidx[(1<<CUBE[i][0])|(1<<CUBE[i][1])]=i;
  char*s=argv[1]; nm=0;
  while(*s){int a,b,k; sscanf(s,"%d-%d%n",&a,&b,&k); s+=k; ec[nm]=a;et[nm]=b;nm++; ec[nm]=b;et[nm]=a;nm++; if(*s==',')s++;}
  int dmin=atoi(argv[2]), dmax=atoi(argv[3]);
  int labs[1000][8]; int nl=0;
  while(nl<1000 && scanf("%d %d %d %d %d %d %d %d",&labs[nl][0],&labs[nl][1],&labs[nl][2],&labs[nl][3],&labs[nl][4],&labs[nl][5],&labs[nl][6],&labs[nl][7])==8) nl++;
  int all=0;
  for(int d=dmin; d<=dmax; d++){
    int found=0;
    for(int l=0;l<nl;l++){
      uint8_t vals[8]; for(int w=0;w<8;w++) vals[w]=(argc>4)?labs[l][w]:(1<<labs[l][w]);
      int cov=0; for(int w=0;w<8;w++) if(EVidx[vals[w]]>=0) cov|=1<<EVidx[vals[w]];
      if(argc>5) cov|=atoi(argv[5]);
      stamp++;
      if(dfs(vals,cov,d,0,-1)){
        found++;
        printf("D %d LAB",d); for(int w=0;w<8;w++)printf(" %d",labs[l][w]); printf(" PATH");
        for(int i=0;i<d;i++)printf(" %d>%d",path[i][0],path[i][1]); printf("\n"); fflush(stdout);
        if(!all) break;
      }
    }
    fprintf(stderr,"depth %d done, found %d, nodes %lld\n",d,found,nodes);
    if(found) break;
  }
}
