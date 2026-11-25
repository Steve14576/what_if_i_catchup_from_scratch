// 第16讲：合法对象、容量、字符串及字段编解码测试，全部可独立重复。
#include <stdio.h>
#include <string.h>
#include <limits.h>
#include "data.h"

static unsigned checks = 0;
static int failed = 0;
static void verify(int condition, const char *label)
{
    checks += 1;
    if (!condition) {
        failed = 1;
        fprintf(stderr, "FAIL: %s\n", label);
    }
}

#define CHECK(x) verify(!!(x), #x)

// BEGIN:reset_copy
static void reset_copy(int16_t *out)
{
    out = NULL;
    (void)out;
}
// END:reset_copy

// BEGIN:redirect
static void redirect(int16_t **slot, int16_t *target)
{
    *slot = target;
}
// END:redirect

// BEGIN:reuse_function
static int16_t *last_raw(int16_t value)
{
    static int16_t saved;
    saved = value;
    return &saved;
}
// END:reuse_function

// BEGIN:layout
struct Reordered {
    uint8_t channel;
    uint32_t tick_ms;
    int16_t raw;
};
// END:layout

static void pointers_arrays(void)
{
    // BEGIN:pointer
    int16_t raw = 4000;
    int16_t *out = &raw;
    *out = 8000;
    printf("raw=%d same_target=%d\n", (int)raw, out == &raw);
    // END:pointer
    CHECK(raw == 8000 && out == &raw);
    reset_copy(out);
    CHECK(out == &raw);
    int16_t other = 9;
    redirect(&out, &other);
    CHECK(out == &other && *out == 9);
    printf("redirected=%d\n", (int)*out);

    // BEGIN:const_pointers
    const int16_t *read_only = &raw;
    int16_t *const fixed = &raw;
    const int16_t *const both = &raw;
    *fixed = 12000;
    read_only = &other;
    printf("fixed_target=%d read_only_target=%d both=%d\n",
           (int)*fixed, (int)*read_only, (int)*both);
    // END:const_pointers
    CHECK(*both == 12000 && *read_only == 9);

    // BEGIN:array
    int16_t readings[4] = {4000, 8000, 16000, 24000};
    size_t capacity = sizeof readings / sizeof readings[0];
    int16_t *p = readings;
    int16_t (*whole)[4] = &readings;
    printf("array_bytes=%zu pointer_bytes=%zu capacity=%zu\n",
           sizeof readings, sizeof p, capacity);
    printf("next=%d distance=%td whole_bytes=%zu\n",
           (int)*(p + 1), (readings + 4) - p, sizeof *whole);
    // END:array
    CHECK(capacity == 4 && sizeof readings == 8 && *(p+1) == 8000);
    CHECK((readings+4)-p == 4 && whole == &readings);
    for (size_t i=0; i<capacity; i+=1) {
        CHECK(p[i] == *(p+i));
    }
    // BEGIN:matrix
    int16_t rows[2][4] = {{1,2,3,4}, {5,6,7,8}};
    int16_t (*row)[4] = rows;
    printf("row_bytes=%zu row1_col2=%d\n", sizeof *row, (int)row[1][2]);
    // END:matrix
    CHECK(sizeof *row == 8 && row[1][2] == 7);

    // BEGIN:alias
    int16_t shared = 5;
    int16_t *a = &shared;
    int16_t *b = a;
    *a = 7;
    printf("alias sees=%d\n", (int)*b);
    // END:alias
    CHECK(*b == 7);
    int16_t *first = last_raw(4000);
    int16_t *second = last_raw(8000);
    CHECK(first == second && *first == 8000);
    printf("static_reuse first=%d second=%d\n", (int)*first, (int)*second);
    // BEGIN:overlap
    unsigned char bytes[5] = {1,2,3,4,5};
    memmove(bytes + 1, bytes, 4);
    printf("overlap=%u,%u,%u,%u,%u\n",
           (unsigned)bytes[0], (unsigned)bytes[1], (unsigned)bytes[2],
           (unsigned)bytes[3], (unsigned)bytes[4]);
    // END:overlap
    const unsigned char expected[5] = {1,1,2,3,4};
    CHECK(memcmp(bytes, expected, sizeof bytes) == 0);
}

static void strings(void)
{
    // BEGIN:string
    char name[] = "ADC";
    const char *label = "ADC";
    printf("string_bytes=%zu length=%zu pointer_bytes=%zu\n",
           sizeof name, strlen(name), sizeof label);
    name[0] = 'X';
    printf("name=%s label=%s\n", name, label);
    // END:string
    CHECK(sizeof name == 4 && strlen(name) == 3 && name[0] == 'X');
    // BEGIN:format
    char line[8];
    int needed = snprintf(line, sizeof line, "CH%u=%d", 2u, 3000);
    int truncated = (needed >= 0 && (size_t)needed >= sizeof line);
    printf("formatted=%s needed=%d truncated=%d\n", line, needed, truncated);
    // END:format
    CHECK(needed == 8 && truncated && strcmp(line,"CH2=300") == 0);
    char padded[8] = {0};
    memcpy(padded, "ADC", 4);
    CHECK(strlen(padded) == 3);
}

static void read_and_capture(void)
{
    int16_t raw = 123;
    CHECK(read_raw(0,&raw) == DATA_OK && raw == 4000);
    raw = 123;
    CHECK(read_raw(1,&raw) == READ_FAILED && raw == 123);
    CHECK(read_raw(4,&raw) == BAD_ARGUMENT && raw == 123);
    CHECK(read_raw(0,NULL) == BAD_ARGUMENT);
    printf("read_fail_keeps=%d\n", (int)raw);

    Sample dst[6];
    const Sample sentinel = {.channel=99, .raw=123, .tick_ms=987};
    size_t used = 9;
    CHECK(capture(NULL,4,&used,0) == BAD_ARGUMENT && used == 9);
    CHECK(capture(dst,4,NULL,0) == BAD_ARGUMENT);
    for (size_t cap=0; cap<=6; cap+=1) {
        for (unsigned mask=0; mask<16; mask+=1) {
            for (size_t i=0; i<6; i+=1) { dst[i] = sentinel; }
            used = 9;
            int status = capture(dst, cap, &used, mask);
            if (cap<4) {
                CHECK(status == NO_SPACE && used == 0);
            } else {
                CHECK(status == (mask ? READ_FAILED : DATA_OK));
                size_t count = 0;
                for (unsigned ch=0; ch<4; ch+=1) {
                    if (!(mask & (1u<<ch))) {
                        CHECK(dst[count].channel == ch && dst[count].raw == ((const int16_t[]){4000,8000,16000,24000})[ch]
                              && dst[count].tick_ms == 1000u+ch);
                        count += 1;
                    }
                }
                CHECK(used == count);
            }
            for (size_t i=used; i<6; i+=1) {
                CHECK(dst[i].channel == 99 && dst[i].raw == 123 && dst[i].tick_ms == 987);
            }
        }
    }
    capture(dst,4,&used,2u);
    printf("capture used=%zu channels=%u,%u,%u\n", used,
           (unsigned)dst[0].channel,(unsigned)dst[1].channel,(unsigned)dst[2].channel);
}

static void layout_and_codec(void)
{
    printf("layout Sample=%zu align=%zu offsets=%zu,%zu,%zu Reordered=%zu\n",
           sizeof(Sample), _Alignof(Sample), offsetof(Sample,channel),
           offsetof(Sample,raw), offsetof(Sample,tick_ms), sizeof(struct Reordered));
    CHECK(offsetof(Sample,channel) == 0);
    CHECK(offsetof(Sample,raw)<offsetof(Sample,tick_ms));
    CHECK(sizeof(Sample) >= sizeof(uint8_t)+sizeof(int16_t)+sizeof(uint32_t));
    Sample value = {.channel=2, .raw=-100, .tick_ms=0x01020304u};
    // BEGIN:struct_copy
    Sample copy = value;
    copy.raw = 5;
    Sample *ps = &value;
    printf("original=%d copy=%d pointer_member=%d\n", (int)value.raw, (int)copy.raw, (int)ps->raw);
    // END:struct_copy
    CHECK(value.raw == -100 && copy.raw == 5);
    uint16_t word = 0x1234u;
    unsigned char object_bytes[sizeof word];
    memcpy(object_bytes, &word, sizeof word);
    printf("host_word_bytes=%02X %02X\n", (unsigned)object_bytes[0], (unsigned)object_bytes[1]);

    uint8_t packet[10];
    size_t used = 99;
    const uint8_t expected[8] = {1,2,0xFF,0x9C,1,2,3,4};
    CHECK(encode(&value,packet,sizeof packet,&used) == DATA_OK && used == PACKET_SIZE);
    CHECK(memcmp(packet, expected,8) == 0);
    printf("packet=");
    for (size_t i=0;i<used;i+=1) { printf("%s%02X", i ? " " : "", (unsigned)packet[i]); }
    puts("");
    for (size_t cap=0;cap<8;cap+=1) {
        memset(packet,0xA5,sizeof packet);
        used=99;
        CHECK(encode(&value,packet,cap,&used) == NO_SPACE && used == 0);
        for(size_t i=0;i<sizeof packet;i+=1){ CHECK(packet[i] == 0xA5); }
    }
    CHECK(encode(NULL,packet,8,&used) == BAD_ARGUMENT);
    CHECK(encode(&value,NULL,8,&used) == BAD_ARGUMENT);
    CHECK(encode(&value,packet,8,NULL) == BAD_ARGUMENT);
    Sample bad_channel = {.channel=4,.raw=1,.tick_ms=0};
    memset(packet,0xA5,sizeof packet);
    CHECK(encode(&bad_channel,packet,8,&used) == BAD_PACKET && used == 0);
    CHECK(packet[0] == 0xA5 && packet[7] == 0xA5);
    for(size_t length=0;length<=10;length+=1){
        Sample decoded = {.channel=99,.raw=123,.tick_ms=987};
        memcpy(packet,expected,8);
        int result = decode(packet,length,&decoded);
        if(length==8){ CHECK(result==DATA_OK && decoded.raw==-100 && decoded.tick_ms==0x01020304u); }
        else { CHECK(result==BAD_PACKET && decoded.channel==99 && decoded.raw==123 && decoded.tick_ms==987); }
    }
    CHECK(decode(NULL,8,&value) == BAD_ARGUMENT);
    CHECK(decode(packet,8,NULL) == BAD_ARGUMENT);
    Sample unchanged = {.channel=99,.raw=123,.tick_ms=987};
    memcpy(packet,expected,8); packet[0]=2;
    CHECK(decode(packet,8,&unchanged) == BAD_PACKET && unchanged.raw==123);
    memcpy(packet,expected,8); packet[1]=4;
    CHECK(decode(packet,8,&unchanged) == BAD_PACKET && unchanged.raw==123);
    const int16_t raws[] = {-32768,-100,-1,0,1,100,32767};
    const uint32_t ticks[] = {0,1,0x01020304u,UINT32_MAX};
    for(unsigned ch=0;ch<4;ch+=1){
        for(size_t r=0;r<sizeof raws/sizeof raws[0];r+=1){
            for(size_t t=0;t<sizeof ticks/sizeof ticks[0];t+=1){
                Sample src = {.channel=(uint8_t)ch,.raw=raws[r],.tick_ms=ticks[t]};
                Sample dst = {0};
                CHECK(encode(&src,packet,8,&used) == DATA_OK && used == 8);
                CHECK(decode(packet,used,&dst) == DATA_OK);
                CHECK(src.channel==dst.channel && src.raw==dst.raw && src.tick_ms==dst.tick_ms);
            }
        }
    }
    puts("codec: short buffers, invalid headers,112 field corners passed");
}

int main(void)
{
    _Static_assert(CHAR_BIT==8,"This teaching packet uses8-bit octets");
    pointers_arrays(); strings(); read_and_capture(); layout_and_codec();
    printf("CHECKS=%u RESULT=%s\n", checks, failed ? "FAIL" : "OK");
    return failed ? 1 : 0;
}
