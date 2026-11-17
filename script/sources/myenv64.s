; myenv64.s —— Task 2.d：执行 /usr/bin/env，并传入 3 个环境变量
; 方法一（call/pop），argv 与 envp 都构造在代码段的数据区里，机器码不含 0 字节。
;
; 数据区（相对 rbx 的偏移）：
;   0 .. 12   "/usr/bin/env"      + 0xFF（13 字节）
;   13.. 22   "aaa=hello"         + 0xFF（10 字节）
;   23.. 32   "bbb=world"         + 0xFF（10 字节）
;   33.. 48   "ccc=hello world"   + 0xFF（16 字节）
;   49.. 64   argv[]: { &"/usr/bin/env", 0 }
;   65.. 96   envp[]: { &"aaa=hello", &"bbb=world", &"ccc=hello world", 0 }
section .text
  global _start
_start:
  jmp short two
one:
  pop rbx                   ; rbx = 数据区基址
  xor rax, rax              ; al = 0
  mov byte [rbx+12], al     ; "/usr/bin/env"     结尾 0xFF -> 0
  mov byte [rbx+22], al     ; "aaa=hello"        结尾 0xFF -> 0
  mov byte [rbx+32], al     ; "bbb=world"        结尾 0xFF -> 0
  mov byte [rbx+48], al     ; "ccc=hello world"  结尾 0xFF -> 0
  mov [rbx+49], rbx         ; argv[0] = &"/usr/bin/env"
  mov [rbx+57], rax         ; argv[1] = 0
  lea rax, [rbx+13]
  mov [rbx+65], rax         ; env[0] = &"aaa=hello"
  lea rax, [rbx+23]
  mov [rbx+73], rax         ; env[1] = &"bbb=world"
  lea rax, [rbx+33]
  mov [rbx+81], rax         ; env[2] = &"ccc=hello world"
  xor rax, rax
  mov [rbx+89], rax         ; env[3] = 0（数组结束标记）
  mov rdi, rbx              ; rdi = &"/usr/bin/env"
  lea rsi, [rbx+49]         ; rsi = &argv[0]
  lea rdx, [rbx+65]         ; rdx = &envp[0]  <-- 第三参数：环境变量数组
  mov al, 59                ; rax = 59（execve）
  syscall
two:
  call one
  db '/usr/bin/env', 0xFF
  db 'aaa=hello', 0xFF
  db 'bbb=world', 0xFF
  db 'ccc=hello world', 0xFF
  times 48 db 0xAA          ; argv[]（16 字节）+ envp[]（32 字节）占位
