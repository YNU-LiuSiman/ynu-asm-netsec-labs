/* Task 7：调用 sleep(1)，用来测试 LD_PRELOAD 的效果 */
#include <unistd.h>
int main()
{
  sleep(1);
  return 0;
}
