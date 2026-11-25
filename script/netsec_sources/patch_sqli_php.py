# -*- coding: utf-8 -*-
"""
patch_sqli_php.py —— 在 VM 内把 SQL 注入实验的两个 PHP 页面改写成 prepared statement
====================================================================================

用法（在 VM 上运行）：python3 patch_sqli_php.py
输入：/home/seed/161/exp3/php_orig/{unsafe_home.php,unsafe_edit_backend.php}（容器里取出的原件）
输出：/home/seed/161/exp3/php_safe/{unsafe_home.php,unsafe_edit_backend.php}

只替换「查询/更新语句」那一段，页面其余代码原样保留，
这样防护前后两张截图里的页面除此之外没有任何差别。
"""
import os

BASE = "/home/seed/161/exp3"
ORIG = os.path.join(BASE, "php_orig")
SAFE = os.path.join(BASE, "php_safe")

HOME_NEW = '''$sql = "SELECT id, name, eid, salary, birth, ssn, phoneNumber, address, email,nickname,Password
      FROM credential
      WHERE name= ? and Password=?";
      $stmt = $conn->prepare($sql);
      if (!$stmt) {
        die('prepare failed [' . $conn->error . "]\\n");
      }
      $stmt->bind_param("ss", $input_uname, $hashed_pwd);
      if (!$stmt->execute()) {
        die('execute failed [' . $stmt->error . "]\\n");
      }
      $result = $stmt->get_result();
      '''

EDIT_NEW = '''  // Task 4: prepared statement 版本，payload 只会被当成普通字符串
  if($input_pwd!=''){
    $hashed_pwd = sha1($input_pwd);
    $_SESSION['pwd'] = $hashed_pwd;
    $stmt = $conn->prepare("UPDATE credential SET nickname=?,email=?,address=?,Password=?,PhoneNumber=? where ID=?");
    $stmt->bind_param("sssssi", $input_nickname, $input_email, $input_address, $hashed_pwd, $input_phonenumber, $id);
  }else{
    $stmt = $conn->prepare("UPDATE credential SET nickname=?,email=?,address=?,PhoneNumber=? where ID=?");
    $stmt->bind_param("ssssi", $input_nickname, $input_email, $input_address, $input_phonenumber, $id);
  }
  $stmt->execute();
  $stmt->close();
'''


def patch(path, start_mark, end_mark, new_text, out_name):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    a = text.index(start_mark)
    b = text.index(end_mark)
    assert a < b, "标记顺序不对"
    new = text[:a] + new_text + text[b:]
    os.makedirs(SAFE, exist_ok=True)
    out = os.path.join(SAFE, out_name)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print("%-28s %6d -> %6d bytes, %s" % (out_name, len(text), len(new), out))
    return out


patch(os.path.join(ORIG, "unsafe_home.php"),
      '$sql = "SELECT id, name',
      "/* convert the select return result",
      HOME_NEW, "unsafe_home.php")

patch(os.path.join(ORIG, "unsafe_edit_backend.php"),
      "  // Don't do this",
      "  $conn->close();",
      EDIT_NEW, "unsafe_edit_backend.php")
