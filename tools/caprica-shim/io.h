#pragma once
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#define _O_BINARY 0
#define _O_RDONLY O_RDONLY
#define _O_SEQUENTIAL 0
#define _open open
#define _close close
#define _read read
#define _stat64 stat64
#define _fstat64 fstat64
#define _filelengthi64(fd) lseek64(fd,0,SEEK_END)
inline int _eof(int fd){char c; ssize_t r=pread(fd,&c,1,lseek(fd,0,SEEK_CUR)); return r==0?1:0;}
