/* Task 7：覆盖 libc 的 sleep()，用于验证 LD_PRELOAD 是否对 Set-UID 程序生效 */
#include <stdio.h>
void sleep (int s)
{
  /* If this is invoked by a privileged program, you can do damages here! */
  printf("I am not sleeping!\n");
}
