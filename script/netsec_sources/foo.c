/* Task 5：打印当前进程的全部环境变量，用于做成 Set-UID 程序观察环境变量继承 */
#include <stdio.h>
#include <stdlib.h>

extern char **environ;
int main()
{
  int i = 0;
  while (environ[i] != NULL) {
    printf("%s\n", environ[i]);
    i++;
  }
}
