; mysh_bash64.s —— Task 2.c：执行 /bin/bash -c "echo hello; ls -la"
; 方法一（call/pop），argv 共 4 个元素，机器码中不含 0 字节。
;
; 数据区（相对 rbx 的偏移）：
;   0 .. 9    "/bin/bash"  + 0xFF 占位（10 字节）
;   10..12    "-c"         + 0xFF 占位（3 字节）
;   13..31    "echo hello; ls -la" + 0xFF 占位（19 字节）
;   32..63    argv[0..3]（4 × 8 字节，先填 0xAA 占位）
section .text
  global _start
_start:
  jmp short two
one:
  pop rbx                   ; rbx = 数据区基址（&"/bin/bash"）
  xor rax, rax              ; al = 0，用于写字符串结尾
  mov byte [rbx+9], al      ; "/bin/bash" 的 0xFF -> 0
  mov byte [rbx+12], al     ; "-c" 的 0xFF -> 0
  mov byte [rbx+31], al     ; 命令串的 0xFF -> 0
  mov [rbx+32], rbx         ; argv[0] = &"/bin/bash"
  lea rax, [rbx+10]         ; rax = &"-c"
  mov [rbx+40], rax         ; argv[1]
  lea rax, [rbx+13]         ; rax = &"echo hello; ls -la"
  mov [rbx+48], rax         ; argv[2]
  xor rax, rax
  mov [rbx+56], rax         ; argv[3] = 0
  mov rdi, rbx              ; rdi = &"/bin/bash"
  lea rsi, [rbx+32]         ; rsi = &argv[0]
  xor rdx, rdx              ; rdx = 0（envp = NULL）
  mov al, 59                ; rax = 59（execve）
  syscall
two:
  call one
  db '/bin/bash', 0xFF
  db '-c', 0xFF
  db 'echo hello; ls -la', 0xFF
  times 32 db 0xAA          ; argv[] 数组占位（4 × 8 字节）
