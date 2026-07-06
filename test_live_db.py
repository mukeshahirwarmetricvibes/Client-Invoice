import pymysql

try:
    connection = pymysql.connect(
        host='194.59.164.121', 
        user='u432718683_Smart_Invoice', 
        password='Metricvibes@2026', 
        database='u432718683_Smart_Invoice'
    )
    with connection.cursor() as cursor:
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("Tables:", tables)
except Exception as e:
    print(f"Connection Error: {e}")
