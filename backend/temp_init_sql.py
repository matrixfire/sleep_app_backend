
import pymysql
import os
import re

# 数据库配置
host = "192.168.1.200"
port = 3306
user = "root"
password = "Sc123456"

# SQL 文件路径
sql_file_path = r"c:\Users\Administrator\Desktop\新项目\ym_backend\backend\sql\mysql\create_agno_sessions.sql"

def execute_sql_file():
    try:
        # 连接数据库 (不指定 db，因为 SQL 中有 CREATE DATABASE)
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            autocommit=True
        )
        cursor = conn.cursor()

        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # 简单地按分号分割语句 (注意：这种方式处理存储过程或复杂 SQL 可能有问题，但对这个文件够用了)
        # 移除注释
        sql_content = re.sub(r'--.*', '', sql_content)
        statements = sql_content.split(';')

        for statement in statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                    print(f"成功执行: {statement.strip()[:50]}...")
                except Exception as e:
                    print(f"执行失败: {statement.strip()[:50]}..., 错误: {e}")

        cursor.close()
        conn.close()
        print("\n✅ SQL 文件初始化完成！")

    except Exception as e:
        print(f"❌ 连接数据库失败: {e}")

if __name__ == "__main__":
    execute_sql_file()
