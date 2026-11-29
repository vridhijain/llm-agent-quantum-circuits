#include <bits/stdc++.h>
using namespace std;
int ec[32],et[32],nm; int EVidx[256];
struct S{uint8_t v[8]; uint16_t cov; int parent; int8_t mv; int score;};
int main(int argc,char**argv){
  int CUBE[12][2]={{0,1},{1,2},{2,3},{3,0},{4,5},{5,6},{6,7},{7,4},{0,4},{1,5},{2,6},{3,7}};
  for(int i=0;i<256;i++)EVidx[i]=-1;
  for(int i=0;i<12;i++)EVidx[(1<<CUBE[i][0])|(1<<CUBE[i][1])]=i;
  char*s=argv[1]; nm=0; int ue[16][2],nue=0;
  while(*s){int a,b,k; sscanf(s,"%d-%d%n",&a,&b,&k); s+=k; ue[nue][0]=a;ue[nue][1]=b;nue++; ec[nm]=a;et[nm]=b;nm++; ec[nm]=b;et[nm]=a;nm++; if(*s==',')s++;}
  int W=atoi(argv[2]); int maxd=atoi(argv[3]); unsigned seed=argc>4?atoi(argv[4]):1; mt19937 rng(seed);
  vector<vector<S>> layers; vector<S> cur;
  int lab[8];
  while(scanf("%d %d %d %d %d %d %d %d",&lab[0],&lab[1],&lab[2],&lab[3],&lab[4],&lab[5],&lab[6],&lab[7])==8){
    S x; for(int w=0;w<8;w++)x.v[w]=1<<lab[w]; x.cov=0; x.parent=-1; x.mv=-1; x.score=0; cur.push_back(x);}
  layers.push_back(cur);
  auto pot=[&](const S&x){int p=0; int got=0; for(int k=0;k<nue;k++){uint8_t nv=x.v[ue[k][0]]^x.v[ue[k][1]]; int e=EVidx[nv]; if(e>=0&&!((x.cov>>e)&1)&&!((got>>e)&1)){got|=1<<e;p++;}} return p;};
  for(int d=1;d<=maxd;d++){
    vector<S>&prev=layers.back(); vector<S> nxt; unordered_set<string> seen;
    for(int i=0;i<(int)prev.size();i++){
      for(int m=0;m<nm;m++){
        S y=prev[i]; int c=ec[m],t=et[m]; y.v[t]^=y.v[c];
        int e=EVidx[y.v[t]]; if(e>=0) y.cov|=1<<e;
        y.parent=i; y.mv=m;
        string key((char*)y.v,8); key+=(char)(y.cov&255); key+=(char)(y.cov>>8);
        if(!seen.insert(key).second) continue;
        y.score=__builtin_popcount(y.cov)*100+pot(y)*10+(rng()%10);
        nxt.push_back(y);
      }
    }
    if((int)nxt.size()>W){ nth_element(nxt.begin(),nxt.begin()+W,nxt.end(),[](const S&a,const S&b){return a.score>b.score;}); nxt.resize(W);}
    int bestc=0; int bi=-1;
    for(int i=0;i<(int)nxt.size();i++){int c=__builtin_popcount(nxt[i].cov); if(c>bestc){bestc=c;bi=i;}}
    layers.push_back(nxt);
    fprintf(stderr,"d=%d best=%d n=%zu\n",d,bestc,nxt.size());
    int nsol=0;
    for(int bi=0;bi<(int)nxt.size() && nsol<200;bi++) if(__builtin_popcount(nxt[bi].cov)==12){ nsol++;
      vector<int> mv; int idx=bi; for(int L=d;L>=1;L--){ mv.push_back(layers[L][idx].mv); idx=layers[L][idx].parent; }
      S st=layers[0][idx];
      printf("D %d LAB",d); for(int w=0;w<8;w++)printf(" %d",__builtin_ctz(st.v[w])); printf(" PATH");
      for(int k=mv.size()-1;k>=0;k--) printf(" %d>%d",ec[mv[k]],et[mv[k]]); printf("\n");
    }
    if(nsol) return 0;
  }
}
