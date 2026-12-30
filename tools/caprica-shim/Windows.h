#pragma once
#include <dirent.h>
#include <sys/stat.h>
#include <unistd.h>
#include <string>
#include <cstring>
#include <cstdint>
#include <strings.h>
inline bool IsDebuggerPresent(){return false;}
inline void DebugBreak(){}
typedef unsigned int DWORD;
typedef void* HANDLE;
#define INVALID_HANDLE_VALUE ((HANDLE)(intptr_t)-1)
#define FILE_ATTRIBUTE_DIRECTORY 0x10
union ULARGE_INTEGER { struct { uint32_t LowPart, HighPart; }; uint64_t QuadPart; };
struct FILETIME { DWORD dwLowDateTime, dwHighDateTime; };
struct WIN32_FIND_DATA { DWORD dwFileAttributes; FILETIME ftLastWriteTime; DWORD nFileSizeHigh, nFileSizeLow; char cFileName[260]; };
struct ShimFind { DIR* d; std::string base; };
inline bool FindNextFileA(HANDLE h, WIN32_FIND_DATA* o){
  auto* s=(ShimFind*)h; dirent* e=readdir(s->d); if(!e) return false;
  strncpy(o->cFileName,e->d_name,259); o->cFileName[259]=0;
  struct stat st{}; stat((s->base+"/"+e->d_name).c_str(),&st);
  o->dwFileAttributes=S_ISDIR(st.st_mode)?FILE_ATTRIBUTE_DIRECTORY:0;
  uint64_t t=((uint64_t)st.st_mtime+11644473600ULL)*10000000ULL;
  o->ftLastWriteTime={(DWORD)t,(DWORD)(t>>32)}; o->nFileSizeLow=(DWORD)st.st_size; o->nFileSizeHigh=(DWORD)((uint64_t)st.st_size>>32);
  return true; }
inline HANDLE FindFirstFileA(const char* p, WIN32_FIND_DATA* o){
  std::string b(p); auto k=b.find_last_of('/'); if(k!=std::string::npos) b=b.substr(0,k); DIR* d=opendir(b.c_str());
  if(!d) return INVALID_HANDLE_VALUE; auto* s=new ShimFind{d,b}; if(!FindNextFileA(s,o)) return INVALID_HANDLE_VALUE; return s; }
inline void FindClose(HANDLE h){ auto* s=(ShimFind*)h; closedir(s->d); delete s; }
#define UNLEN 256
#define MAX_COMPUTERNAME_LENGTH 31
inline bool GetComputerNameA(char* b, DWORD*){ strcpy(b,"build"); return true; }
inline bool GetUserNameA(char* b, DWORD*){ strcpy(b,"build"); return true; }
