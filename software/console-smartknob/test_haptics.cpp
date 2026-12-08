#include "haptics.h"
#include <cassert>
#include <limits>
using namespace console_knob;
int main() {
    Detents d;
    d.reset(Profile::Master,18,8);
    const auto level=d.update(18,0);
    assert(level.index==8 && std::fabs(level.volts)<.00001f);
    const auto span=d.span;
    assert(d.update(18+.57f*span,0).index==8);
    assert(d.update(18+.59f*span,0).index==9);
    assert(d.update(18+.44f*span,0).index==9);
    assert(d.update(18+.41f*span,0).index==8);
    assert(d.update(18+5.8f*span,0).index==14);
    const auto end=d.update(1000,0);
    assert(end.index==20 && end.volts==-volts_max);
    assert(d.update(-1000,0).volts==volts_max);
    assert(d.update(100,19).volts==0);
    assert(d.update(std::numeric_limits<float>::quiet_NaN(),0).volts==0);
    d.reset(Profile::Scenes,19,3);
    assert(d.update(19+1,0).index==3);
    d.reset(Profile::Off,0,0);
    assert(d.update(100,3).volts==0);
    Parser p;
    Frame got{};
    uint8_t bytes[frame_size];
    encode({host_tag,sync,1,20,1},bytes); // embedded sync byte
    assert(p.read(0xff,host_tag,got)==false);
    for (unsigned i=0;i<frame_size;++i) assert(p.read(bytes[i],host_tag,got)==(i==6));
    assert(got.seq==sync && got.value==20);
    bytes[4]^=1;
    for (auto b:bytes) assert(!p.read(b,host_tag,got));
    encode({host_tag,9,2,3,1},bytes);
    bool resync=false;
    for (auto b:bytes) resync|=p.read(b,host_tag,got);
    assert(resync && got.seq==9);
    Link l;
    assert(!l.enabled(1000));
    assert(!l.accept({host_tag,9,99,0,1},1200));
    assert(l.accept(got,0xfffffff0u));
    assert(!l.accept(got,31));
    assert(l.enabled(31)); // clock wrap
    assert(!l.enabled(200));
    assert(l.accept({host_tag,10,2,0,0},210));
    assert(!l.enabled(211));
}
