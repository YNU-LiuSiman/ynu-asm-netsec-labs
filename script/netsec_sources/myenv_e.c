/* Task 3 Step 2 用：把 execve 的第三个参数由 NULL 改成 environ */
#include <unistd.h>

extern char **environ;
int main()
{
  char *argv[2];

  argv[0] = "/usr/bin/env";
  argv[1] = NULL;
  execve("/usr/bin/env", argv, environ);
  return 0 ;
}
