import pymysql
from pymysql.constants import CLIENT

try:
    connection = pymysql.connect(
        host='194.59.164.121', 
        user='u432718683_Smart_Invoice', 
        password='Metricvibes@2026', 
        database='u432718683_Smart_Invoice',
        client_flag=CLIENT.MULTI_STATEMENTS
    )
    with connection.cursor() as cursor:
        with open(r'd:\Smart Invoice\database\schema.sql', 'r', encoding='utf-8') as f:
            sql = f.read()
        
        # Remove CREATE DATABASE and USE statements
        import re
        sql = re.sub(r'CREATE DATABASE IF NOT EXISTS smart_invoice.*?;', '', sql, flags=re.DOTALL)
        sql = re.sub(r'USE smart_invoice;', '', sql)
        
        cursor.execute(sql)
    connection.commit()
    print("Live database successfully initialized!")
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'connection' in locals() and connection:
        connection.close()
