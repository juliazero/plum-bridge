
#include <cassert>
#include <cstring>
#include <cstdio>
#include "plum_status_fallback.h"
using namespace PlumStatus;
int main() {
  uint8_t out[80], ip[]={192,0,2,3},mask[]={255,255,255,0},gw[]={192,0,2,1};
  const uint8_t status[]={0x68,0x31,0,0x45,0x56,0x30,5,0xb0,1,0,0,0,0,255,255,255,0,0,0,0,0,0,192,0,2,3,255,255,255,0,192,0,2,1,1,4,90,1,0,0,0,0,4,'T','E','S','T',0x80,0x16};
  assert(network(out,ip,mask,gw,true,true,4,90,"TEST",4)==sizeof status);
  assert(!memcmp(out,status,sizeof status));
  const uint8_t ver[]={0x68,0x19,0,0x45,0x56,0x30,5,0xc0,0xff,0xff,5,0x7a,0,0,0,0,15,0,3,0,0,0,0x56,0xb2,0x16};
  assert(version(out,0x0F030000)==sizeof ver);
  assert(!memcmp(out,ver,sizeof ver));
  assert(network(out,ip,mask,gw,true,true,4,90,"",33)==0);
  assert(network(out,ip,mask,gw,true,true,4,90,"\xc5",1)==0);
  assert(network(out,ip,mask,gw,false,true,4,90,"",0)==45);
  assert(out[34]==0 && out[35]==0 && out[36]==0 && out[37]==0);
  Parser a; uint32_t now=0;
  for(size_t i=0;i<sizeof status;i++) assert(a.feed(status[i],++now)==(i==sizeof(status)-1));
  assert(a.h[4]==0x56);
  uint8_t bad[sizeof status]; memcpy(bad,status,sizeof status); bad[24]^=1;
  for(auto b:bad) assert(!a.feed(b,++now));
  uint8_t request[]={0x68,10,0,0x56,0x45,0x1d,7,0x30,0,0x16};
  request[8]=checksum(request,8);
  a.feed(0x68,++now); now+=101;
  for(size_t i=0;i<10;i++) assert(a.feed(request[i],++now)==(i==9));
  assert(a.h[3]==0x56 && a.h[4]==0x45 && a.h[7]==0x30 && a.len==10);
  Ownership o;
  uint8_t master[]={0x68,86,1,0,0x45,0x1d,7,0x08};
  o.sample(100,true);
  for(unsigned t=1000;t<=3000;t+=1000) o.observe(master,342,t);
  assert(!o.permit(20000,request,10));
  o.sample(20000,false);
  assert(o.seen==0);
  for(unsigned t=21000;t<=23000;t+=1000) o.observe(master,342,t);
  assert(!o.permit(23000,request,10));
  assert(!o.permit(30000,request,10)); // stale master
  for(unsigned t=30000;t<=32000;t+=1000) o.observe(master,342,t);
  assert(o.permit(32000,request,10));
  o.last_status=32000;
  assert(!o.permit(33000,request,10)); // rate limit
  o.observe(master,342,36000);
  assert(o.permit(37000,request,10));
  request[3]=0x51;
  assert(!o.permit(37000,request,10)); // never impersonate thermostat
  request[3]=0x56;
  o.sample(37000,true);
  assert(!o.permit(37000,request,10));
  o.sample(38000,false);
  for(unsigned t=48000;t<=50000;t+=1000) o.observe(master,342,t);
  assert(o.permit(50000,request,10));
  o.observe(status,sizeof status,50000);
  assert(!o.permit(50000,request,10)); // another ecoNET observed
  // Synthetic configuration message containing an arbitrary non-secret test token.
  uint8_t testconfig[]={0x68,17,0,0,0x50,0x1d,7,0x3c,0x00,0x68,0x16,0x11,0x00,0x22,0x33,0,0x16};
  testconfig[15]=checksum(testconfig,15);
  PrivacyGate gate;
  uint8_t chunk[8],joined[256]; size_t used=0;uint32_t t=10;
  auto append=[&](uint8_t b) {
    size_t n=gate.feed(b,t++,chunk);
    memcpy(joined+used,chunk,n);used+=n;
  };
  for(auto b:request) append(b);
  for(auto b:testconfig) append(b);
  for(auto b:status) append(b);
  assert(used==sizeof(request)+sizeof(status));
  assert(!memcmp(joined,request,sizeof(request)));
  assert(!memcmp(joined+sizeof(request),status,sizeof(status)));
  assert(gate.dropped==1);
  // Same class with corrupt BCC is still suppressed.
  used=0;testconfig[15]^=1;
  for(auto b:testconfig) append(b);
  assert(used==0 && gate.dropped==2);
  // Fragmentation across reads (short gaps) must not leak the header or body.
  used=0;
  for(size_t i=0;i<sizeof(testconfig);i++) {
    append(testconfig[i]);
    if(i==6 || i==10) t+=30;
  }
  assert(used==0 && gate.dropped==3);
  // Invalid short frame and noise resynchronize at the next valid header.
  used=0;
  append(0x00);append(0xff);append(0x68);append(4);append(0);
  for(auto b:status) append(b);
  assert(used==sizeof(status) && !memcmp(joined,status,sizeof(status)));
  puts("PASS: recognized config frames suppressed, synthetic corrupt checksum, fragmentation, normal frame preservation");
  puts("PASS: TCP ownership, reconnect, stale heartbeat, rate limit, exact address, competing device");
  puts("PASS: byte-exact PyPlumIO status and version, invalid checksum, timeout, length, disconnected status");
}
