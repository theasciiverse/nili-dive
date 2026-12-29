/* Nili's runtime looks at files with statx, which musl has only since 1.2.5;
   Ubuntu 24.04 has 1.2.4. The same call to the kernel. */
#include <sys/syscall.h>
#include <unistd.h>

int statx(int dir, const char *path, int flags, unsigned mask, void *out)
{
	return syscall(SYS_statx, dir, path, flags, mask, out);
}
