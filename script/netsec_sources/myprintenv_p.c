/* Task 2 Step 2 用：把 myprintenv.c 中「子进程打印」改为「父进程打印」
   改动只有两行：子进程分支的 printenv() 注释掉，父进程分支的 printenv() 放开。 */
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>

extern char **environ;
void printenv()
{
  int i = 0;
  while (environ[i] != NULL) {
     printf("%s\n", environ[i]);
     i++;
  }
}

void main()
{
  pid_t childPid;
  switch(childPid = fork()) {
    case 0: /* child process */
      //printenv();
      exit(0);
    default: /* parent process */
      printenv();
      exit(0);
    }
}
