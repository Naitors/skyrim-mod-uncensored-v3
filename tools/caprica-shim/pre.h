#pragma once
#include <cstring>
#include <cstdint>
#include <climits>
#include <cstdio>
#include <strings.h>
#include <x86intrin.h>
#define _stricmp strcasecmp
#define _strnicmp strncasecmp
#define strnicmp strncasecmp
#define _byteswap_ushort __builtin_bswap16
#define _byteswap_ulong __builtin_bswap32
#define _byteswap_uint64 __builtin_bswap64
inline int _itoa_s(int v,char*b,size_t n,int){ return snprintf(b,n,"%d",v)<(int)n?0:1; }
#include <algorithm>
