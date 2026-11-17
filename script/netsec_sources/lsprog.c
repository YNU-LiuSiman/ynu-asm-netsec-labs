/* Task 6：Set-UID 程序里用相对路径 system("ls")
   编译后 chown root + chmod 4755 做成特权程序 */
int main()
{
  system("ls");
  return 0;
}
