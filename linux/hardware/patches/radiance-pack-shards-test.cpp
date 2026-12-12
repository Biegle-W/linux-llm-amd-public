#include "pack_shard.h"
#include <cassert>
#include <vector>
#include <random>
#include <climits>
int main() {
    std::mt19937 rng(7900);
    for (int t=0;t<10000;t++) {
        int w=1+rng()%257,p=w+rng()%257,n=1+rng()%64,off=rng()%32;
        int len=(n-1)*p+w;
        std::vector<uint8_t> input(off+len),out(w*n+2,0x55);
        for (auto& b:input) b=rng();
        auto src=input.data()+off;
        assert(rad_pack_shard(out.data()+1,w*n,src,len,w,p,n));
        for (int i=0;i<w*n;i++) assert(out[i+1]==src[i/w*p+i%w]);
        assert(out.front()==0x55 && out.back()==0x55);
        assert(!rad_pack_shard(out.data(),w*n-1,src,len,w,p,n));
        assert(!rad_pack_shard(out.data(),w*n,src,len-1,w,p,n));
        assert(!rad_pack_shard(out.data(),w*n,src,len,w,w-1,n));
    }
    for (int bad:{-1,0}) {
        assert(!rad_pack_shard(nullptr,2,nullptr,2,bad,2,1));
        assert(!rad_pack_shard(nullptr,2,nullptr,2,1,2,bad));
    }
    assert(!rad_pack_shard(nullptr,INT64_MAX,nullptr,INT64_MAX,1,INT64_MAX,2));
    assert(!rad_pack_shard(nullptr,INT64_MAX,nullptr,INT64_MAX,2,2,INT64_MAX));
}
